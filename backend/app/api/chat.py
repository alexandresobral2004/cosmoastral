"""Chat para perguntar sobre o próprio mapa (plano Mestre): histórico, cota mensal e resposta presa às fontes."""
import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import delete, update
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import Session

from app.api.dependencies import chat_rate_limit, require_user
from app.core.database import get_db
from app.models.database import BirthChart, ChatMessage, ChatUsage, Subscription, User
from app.services import ai_tokens
from app.services import chat_service as chat
from app.services import jev_service
from app.services.plans import is_admin, plan_of, quota_for

router = APIRouter(prefix="/chat")

HISTORY_LIMIT = 40  # mensagens devolvidas à tela


class MessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=chat.MAX_QUESTION)


def _limits(db: Session, user: User) -> Dict[str, Any]:
    """Cota do chat no mês. `limite` None significa sem limite (administrador): nem a regra dos 7 dias se aplica."""
    plan = plan_of(user)
    limit: Optional[int] = None
    if not is_admin(user):
        sub = (db.query(Subscription).filter(Subscription.user_id == user.id, Subscription.status == "authorized")
               .order_by(Subscription.id.desc()).first())
        limit = quota_for(plan, sub.authorized_at if sub else None)["mensagens_chat_mes"]
    usage = db.query(ChatUsage).filter_by(user_id=user.id, period=chat.month_period()).first()
    used = usage.used if usage else 0
    return {"plano": plan.id, "habilitado": plan.mensagens_chat_mes > 0, "limite": limit, "usadas": used,
            "restantes": None if limit is None else max(0, limit - used), "renova_em": chat.next_reset().isoformat()}


def _erro(status_code: int, detail: str, code: str, **extra: Any) -> HTTPException:
    """Erro do chat: `detail` é a frase para a tela; `code` é para o frontend decidir o que fazer."""
    return HTTPException(status_code=status_code, detail={"detail": detail, "code": code, **extra})


def _cota_esgotada(renova_em: str) -> HTTPException:
    renova = datetime.fromisoformat(renova_em).strftime("%d/%m")
    return _erro(429, f"Você usou todas as perguntas deste mês. Elas voltam em {renova}.", "chat_quota_exhausted",
                 renova_em=renova_em)


def _reserve(db: Session, user_id: int, period: str, limite: Optional[int]) -> bool:
    """Reserva uma pergunta numa única instrução. Quem estoura a cota não consegue linha: não há janela entre ler e gravar.
    `limite` None (sem limite) só incrementa o contador do mês."""
    if limite is not None and limite <= 0:
        return False
    tabela = ChatUsage.__table__
    insert = postgresql.insert if db.get_bind().dialect.name == "postgresql" else sqlite.insert
    stmt = insert(tabela).values(user_id=user_id, period=period, used=1).on_conflict_do_update(
        index_elements=["user_id", "period"],
        set_={"used": tabela.c.used + 1},
        where=None if limite is None else tabela.c.used < limite,
    ).returning(tabela.c.used)
    reservada = db.execute(stmt).first() is not None
    db.commit()
    return reservada


def _devolve(db: Session, user_id: int, period: str) -> None:
    """Devolve a pergunta reservada (resposta segura, sem fonte ou erro da IA). Sem uso, a linha do mês sai."""
    tabela = ChatUsage.__table__
    do_mes = (tabela.c.user_id == user_id, tabela.c.period == period)
    db.execute(update(tabela).where(*do_mes, tabela.c.used > 0).values(used=tabela.c.used - 1))
    db.execute(delete(tabela).where(*do_mes, tabela.c.used <= 0))
    db.commit()


def _message_json(m: ChatMessage) -> Dict[str, Any]:
    content = chat.limpa_marcadores(m.content) if m.role == "assistant" else m.content
    return {"id": m.id, "role": m.role, "content": content,
            "fontes": [], "criada_em": m.created_at.isoformat() if m.created_at else None}  # fontes não voltam no histórico


def _history(db: Session, user: User, limit: int) -> List[ChatMessage]:
    rows = db.query(ChatMessage).filter_by(user_id=user.id).order_by(ChatMessage.id.desc()).limit(limit).all()
    return list(reversed(rows))


def _facts(user: User, db: Session) -> str:
    """Dados do mapa astral e do mapa numerológico do usuário, em texto, para a IA."""
    from app.services.numerology_report import build_report
    from app.services.swiss_ephemeris_calculator import calculate_birth_chart as calculate_swiss

    birth = db.query(BirthChart).filter(BirthChart.user_id == user.id, BirthChart.is_primary == True).first()  # noqa: E712
    if not birth:
        raise _erro(status.HTTP_404_NOT_FOUND, "Complete o seu mapa astral para usar o chat.", "chat_birth_chart_missing")
    try:
        calculated = calculate_swiss(birth_date=birth.birth_date, birth_time=birth.birth_time,
                                     latitude=birth.latitude, longitude=birth.longitude)
    except Exception as e:  # sem o cálculo completo, seguem os signos salvos no mapa
        print(f"[CHAT] Cálculo do mapa falhou, usando os dados salvos: {e}")
        calculated = None
    report = build_report(birth.name, birth.birth_date)
    return chat.chart_facts(birth, calculated) + "\n\n" + chat.numerology_facts(report)


@router.get("/history")
def chat_history(user: User = Depends(require_user), db: Session = Depends(get_db)):
    return {**_limits(db, user), "mensagens": [_message_json(m) for m in _history(db, user, HISTORY_LIMIT)]}


@router.delete("/history")
def clear_history(user: User = Depends(require_user), db: Session = Depends(get_db)):
    """Apaga a conversa. A cota do mês não volta."""
    db.query(ChatMessage).filter_by(user_id=user.id).delete()
    db.commit()
    return {"ok": True}


@router.post("/message", dependencies=[Depends(chat_rate_limit)])
def send_message(body: MessageRequest, user: User = Depends(require_user), db: Session = Depends(get_db)):
    from app.services.ai_provider_service import get_ai_provider, reserve_model_for
    from app.services.rag_service_fastembed import get_rag_service

    question = body.message.strip()
    if not question:
        raise _erro(status.HTTP_422_UNPROCESSABLE_ENTITY, "Escreva sua pergunta.", "chat_empty_question")
    limits = _limits(db, user)
    if not limits["habilitado"]:
        raise _erro(status.HTTP_403_FORBIDDEN, "O chat faz parte do plano Mestre.", "chat_plan_required")
    if limits["limite"] is not None and limits["restantes"] <= 0:
        raise _cota_esgotada(limits["renova_em"])
    ai_tokens.set_scope(user.id, "chat")
    provider = get_ai_provider()
    if not provider:
        raise _erro(status.HTTP_503_SERVICE_UNAVAILABLE, "Serviço de IA não disponível", "chat_ai_unavailable")

    facts = _facts(user, db)
    previous = [{"role": m.role, "content": m.content} for m in _history(db, user, chat.HISTORY_TURNS * 2)]
    rag = get_rag_service()
    periodo = chat.month_period()
    if not _reserve(db, user.id, periodo, limits["limite"]):  # a decisão de cota é esta reserva, não a leitura acima
        raise _cota_esgotada(limits["renova_em"])

    contada, answer, fontes, motivo = False, chat.SAFE_ANSWER, [], "segura"
    try:
        try:
            result = chat.respond(
                question=question, facts=facts, history=previous,
                search=(lambda q, cat: rag._search_recovering_index(q, chat.SEARCH_K, cat)) if rag else (lambda q, cat: []),
                generate=provider.generate_text, check=jev_service.check_chat_answer,
                reserve_model=reserve_model_for(provider),
                ask_jev_topic=jev_service.classify_chat_topic if jev_service.enabled() else None,
            )
        except Exception as e:
            print(f"[CHAT] Falha da IA: {e}")
            raise _erro(status.HTTP_503_SERVICE_UNAVAILABLE, "A IA não respondeu agora. Tente de novo em instantes.",
                        "chat_ai_unavailable")
        motivo = result["motivo"]
        if result["answer"] is not None:  # None: nada passou na conferência do Jev, segue SAFE_ANSWER
            answer = result["answer"]
        if motivo == "respondida":  # resposta entregue pela IA (aceita pelo Jev) grava e conta
            db.add(ChatMessage(user_id=user.id, role="user", content=question))
            db.add(ChatMessage(user_id=user.id, role="assistant", content=answer,
                               fontes=json.dumps(result["sources"], ensure_ascii=False)))
            db.commit()
            contada, fontes = True, result["sources"]
    finally:
        if not contada:
            db.rollback()
            _devolve(db, user.id, periodo)
    return {"answer": answer, "fontes": fontes, "contada": contada, "motivo": motivo, **_limits(db, user)}
