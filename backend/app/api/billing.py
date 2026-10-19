"""Assinaturas: planos, checkout no Mercado Pago, cancelamento e webhook que libera/retira o plano."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.api.dependencies import is_admin, require_account
from app.services.paywall import has_access
from app.core.config import settings
from app.core.database import get_db
from app.models.database import Subscription, User
from app.services import mercadopago_service as mp
from app.services import ai_access
from app.services.plans import PLANS, as_utc, best_plan, in_regret_window, is_paid, plan_of, quota_for

router = APIRouter(prefix="/billing")

# A documentação do Mercado Pago cita o aviso da assinatura com nomes diferentes; aceita todos
PREAPPROVAL_TOPICS = {"subscription_preapproval", "subscription", "preapproval"}


class CheckoutRequest(BaseModel):
    plan: str
    card_token_id: Optional[str] = None  # cartão tokenizado no navegador (MercadoPago.js); sem ele, volta o link do checkout


def _plan_json(plan) -> Dict[str, Any]:
    return {"id": plan.id, "nome": plan.nome, "preco": float(plan.preco), "geracoes_ia_mes": plan.geracoes_ia_mes,
            "mensagens_chat_mes": plan.mensagens_chat_mes, "recursos": plan.recursos}


def _active(db: Session, user: User) -> Optional[Subscription]:
    return (db.query(Subscription).filter(Subscription.user_id == user.id, Subscription.status.in_(("authorized", "paused")))
            .order_by(Subscription.id.desc()).first())


def recompute_user_plan(db: Session, user: User) -> str:
    """O plano é o mais alto entre as assinaturas authorized. Quem cancelou mantém o plano até a data do próximo
    pagamento (já quitado); depois disso, ou sem essa data, volta a free."""
    db.flush()  # a sessão não faz autoflush: sem isso a consulta não vê o status que acabou de mudar
    subs = db.query(Subscription).filter(Subscription.user_id == user.id).all()
    now = datetime.now(timezone.utc)
    authorized = [s for s in subs if s.status == "authorized"]
    paid_until = [s for s in subs if s.status == "cancelled" and s.next_payment_date and as_utc(s.next_payment_date) > now]
    if authorized:
        user.plan, user.plan_until = best_plan([s.plan for s in authorized]), None
    elif paid_until:
        user.plan = best_plan([s.plan for s in paid_until])
        user.plan_until = max(as_utc(s.next_payment_date) for s in paid_until if s.plan == user.plan)
    else:
        user.plan, user.plan_until = "free", None
    return user.plan


@router.get("/diagnostico")
def diagnostico(user: User = Depends(require_account)):
    """Estado da configuração do Mercado Pago (só administradores); nunca devolve o token."""
    if not is_admin(user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Apenas administradores.")
    mp.log_status(f"GET /billing/diagnostico (usuário {user.id})")
    return mp.diagnose()


@router.get("/plans")
def list_plans():
    """Planos e preços para a página de assinatura (público)."""
    mp.log_status("GET /billing/plans")
    return {"planos": [_plan_json(p) for p in PLANS.values()], "pagamentos_ativos": mp.enabled()}


@router.get("/me")
def my_plan(user: User = Depends(require_account), db: Session = Depends(get_db)):
    sub = _active(db, user)
    return {
        "plano": _plan_json(plan_of(user)),
        "acesso": has_access(user),
        "acesso_ate": user.plan_until.isoformat() if user.plan_until else None,
        "limites": {**quota_for(plan_of(user), sub.authorized_at if sub else None),
                    "geracoes_ia_usadas": ai_access.generations_used(db, user.id)},
        "assinatura": None if not sub else {
            "plano": sub.plan, "status": sub.status,
            "proximo_pagamento": sub.next_payment_date.isoformat() if sub.next_payment_date else None,
        },
    }


@router.post("/checkout")
def checkout(body: CheckoutRequest, user: User = Depends(require_account), db: Session = Depends(get_db)):
    """Cria a assinatura. O valor vem do catálogo, não do cliente.

    Com `card_token_id` a cobrança é autorizada aqui mesmo; sem ele, devolve o link do checkout do Mercado Pago.
    """
    print(f"[BILLING] Checkout: usuário {user.id}, plano {body.plan!r}, "
          f"{'cartão tokenizado (pagamento no site)' if body.card_token_id else 'sem cartão (link do Mercado Pago)'}")
    if not is_paid(body.plan):
        print(f"[BILLING] Checkout recusado (400): plano {body.plan!r} não é pago ou não existe")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Escolha um plano pago.")
    if not mp.enabled():
        print(f"[BILLING] Checkout recusado (503): Mercado Pago desligado (usuário {user.id})")
        mp.log_status(f"POST /billing/checkout (plano {body.plan}, usuário {user.id})")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Pagamento indisponível no momento.")
    active = _active(db, user)
    if active:
        print(f"[BILLING] Checkout recusado (409): usuário {user.id} já tem a assinatura {active.id} ({active.plan}, {active.status})")
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,
                            detail="Você já tem uma assinatura. Cancele a atual para trocar de plano.")

    plan = PLANS[body.plan]
    sub = Subscription(user_id=user.id, plan=plan.id, status="pending", amount=plan.preco, payer_email=user.email)
    db.add(sub)
    db.commit()
    try:
        created = mp.create_subscription(reason=f"CosmoAstrologia {plan.nome}", amount=plan.preco,
                                         payer_email=user.email, external_reference=f"sub-{sub.id}",
                                         card_token_id=body.card_token_id)
    except mp.MercadoPagoError as e:
        print(f"[BILLING] Falha ao criar assinatura {sub.id}: {e}")
        db.delete(sub)
        db.commit()
        if body.card_token_id:
            raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED,
                                detail="O cartão não foi aprovado. Confira os dados ou tente outro cartão.")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Não foi possível abrir o pagamento. Tente novamente.")
    sub.mp_preapproval_id = str(created["id"])
    db.commit()
    print(f"[BILLING] Assinatura {sub.id} criada no Mercado Pago: preapproval {created['id']}, status {created.get('status')!r}")
    if body.card_token_id:
        applied = apply_preapproval(db, created)  # libera o plano já, sem esperar o webhook
        db.refresh(user)
        print(f"[BILLING] Checkout concluído: assinatura {sub.id}, status {sub.status!r}, "
              f"plano do usuário {user.id} agora é {user.plan!r}{'' if applied else ' (assinatura não aplicada)'}")
        return {"url": None, "assinatura_id": sub.id, "status": sub.status, "plano": _plan_json(plan_of(user))}
    print(f"[BILLING] Checkout: assinatura {sub.id} aguardando pagamento no link do Mercado Pago (init_point {'presente' if created.get('init_point') else 'AUSENTE'})")
    return {"url": created.get("init_point"), "assinatura_id": sub.id, "status": sub.status}


@router.post("/cancel")
def cancel(user: User = Depends(require_account), db: Session = Depends(get_db)):
    """Cancela no Mercado Pago (para as próximas cobranças).

    Nos 7 primeiros dias (arrependimento): o acesso acaba na hora e a assinatura fica marcada para reembolso.
    Depois disso: não há reembolso e o plano segue até o fim do período já pago.
    """
    sub = _active(db, user)
    if not sub or not sub.mp_preapproval_id:
        print(f"[BILLING] Cancelamento recusado (404): usuário {user.id} sem assinatura ativa")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Você não tem assinatura ativa.")
    print(f"[BILLING] Cancelamento: usuário {user.id}, assinatura {sub.id} ({sub.plan}, preapproval {sub.mp_preapproval_id})")
    try:
        mp.cancel_subscription(sub.mp_preapproval_id)
    except mp.MercadoPagoError as e:
        print(f"[BILLING] Falha ao cancelar {sub.id}: {e}")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Não foi possível cancelar agora. Tente novamente.")
    sub.status = "cancelled"
    refund = in_regret_window(sub.authorized_at)
    if refund:
        sub.refund_due, sub.next_payment_date = True, None
        print(f"[BILLING] Assinatura {sub.id} (usuário {user.id}) cancelada nos 7 dias: reembolsar R$ {sub.amount} no painel do Mercado Pago")
    recompute_user_plan(db, user)
    db.commit()
    print(f"[BILLING] Cancelamento concluído: assinatura {sub.id}, reembolso={refund}, plano do usuário {user.id} agora é {user.plan!r} "
          f"(até {user.plan_until.isoformat() if user.plan_until else 'sem data'})")
    return {"plano": _plan_json(plan_of(user)), "reembolso": refund}


def apply_preapproval(db: Session, data: Dict[str, Any]) -> Optional[Subscription]:
    """Aplica o estado atual de uma assinatura (consultado no Mercado Pago) ao banco e ao plano do usuário."""
    sub = db.query(Subscription).filter(Subscription.mp_preapproval_id == str(data.get("id"))).first()
    ref = str(data.get("external_reference") or "")
    if not sub and ref.startswith("sub-") and ref[4:].isdigit():
        sub = db.get(Subscription, int(ref[4:]))
    if not sub:
        print(f"[BILLING] Assinatura {data.get('id')} sem registro local; ignorada")
        return None

    new_status = str(data.get("status") or sub.status)
    print(f"[BILLING] Aplicando assinatura {sub.id} (preapproval {data.get('id')}): status {sub.status!r} -> {new_status!r}")
    if new_status == "authorized":
        try:
            charged = Decimal(str((data.get("auto_recurring") or {}).get("transaction_amount")))
        except InvalidOperation:
            charged = None
        if charged != Decimal(str(PLANS[sub.plan].preco)):
            print(f"[BILLING] Valor {charged} diferente do plano {sub.plan}; assinatura {sub.id} não liberada")
            return sub
    sub.mp_preapproval_id = str(data["id"])
    sub.status = new_status
    if new_status == "authorized" and not sub.authorized_at:
        sub.authorized_at = datetime.now(timezone.utc)
    raw_next = data.get("next_payment_date")
    if raw_next:
        try:
            sub.next_payment_date = datetime.fromisoformat(str(raw_next).replace("Z", "+00:00"))
        except ValueError:
            pass
    user = db.get(User, sub.user_id)
    if user:
        recompute_user_plan(db, user)
    else:
        print(f"[BILLING] Assinatura {sub.id}: usuário {sub.user_id} não encontrado; plano não recalculado")
    db.commit()
    print(f"[BILLING] Assinatura {sub.id} aplicada: status {sub.status!r}, próximo pagamento {sub.next_payment_date}, "
          f"plano do usuário {sub.user_id} = {user.plan if user else '?'!r}")
    return sub


@router.post("/webhook/mercadopago")
async def mercadopago_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_signature: Optional[str] = Header(None),
    x_request_id: Optional[str] = Header(None),
):
    """Recebe o aviso do Mercado Pago, confere a assinatura e consulta o estado atual da assinatura.

    Responde 200 quando entendeu (ou quando o tópico não interessa) e 5xx se a consulta falhar, para o Mercado Pago repetir.
    """
    if not (settings.MP_WEBHOOK_SECRET or "").strip():
        print("[BILLING] Webhook recusado (503): MP_WEBHOOK_SECRET não configurado")
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Webhook não configurado.")
    try:
        body = await request.json()
    except Exception:
        body = {}
    data_id = request.query_params.get("data.id") or (body.get("data") or {}).get("id")
    topic = request.query_params.get("type") or body.get("type") or body.get("topic")
    print(f"[BILLING] Webhook recebido: tipo={topic!r} id={data_id!r} x-signature={'sim' if x_signature else 'NÃO'} "
          f"x-request-id={'sim' if x_request_id else 'NÃO'}")
    if not mp.verify_signature(x_signature=x_signature, x_request_id=x_request_id,
                               data_id=str(data_id) if data_id else None, secret=settings.MP_WEBHOOK_SECRET):
        print(f"[BILLING] Webhook recusado (401): assinatura não confere (tipo={topic!r} id={data_id!r}); "
              "confira se MP_WEBHOOK_SECRET é a assinatura secreta da mesma aplicação e do mesmo ambiente")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Assinatura inválida.")

    if topic not in PREAPPROVAL_TOPICS or not data_id:
        print(f"[BILLING] Webhook ignorado: tipo={topic!r} id={data_id!r}")
        return {"recebido": True}  # pagamentos da assinatura: o estado da assinatura chega pelo tópico da assinatura
    try:
        current = mp.get_subscription(str(data_id))
    except mp.MercadoPagoError as e:
        print(f"[BILLING] Webhook: não consegui consultar {data_id}: {e}")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail="Tente de novo.")
    print(f"[BILLING] Webhook: assinatura {data_id} consultada no Mercado Pago, status {current.get('status')!r}")
    apply_preapproval(db, current)
    return {"recebido": True}
