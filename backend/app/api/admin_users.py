"""Administração de usuários: listar, editar, tornar admin/premium, ativar/desativar e excluir."""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, EmailStr
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.api.dependencies import is_admin, is_env_admin, env_admin_emails, require_admin
from app.core.database import get_db
from app.models.database import (AiCall, AiUsage, BirthChart, ChatUsage, DailyEmailPref, DailyGuidance, NumerologyPart,
                                 PushSubscription, Subscription, User)
from app.services import ai_tokens
from app.services import mercadopago_service as mp
from app.services.chat_service import month_period
from app.services.plans import PLANS, plan_of

router = APIRouter()

PAGE_SIZE_MAX = 100


class UserPatch(BaseModel):
    name: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None
    is_premium: Optional[bool] = None
    plan_granted: Optional[str] = None  # essencial, completo ou mestre; "free" tira o plano liberado


def _usage(db: Session, ids: List[int]) -> dict:
    """Consumo de IA e de chat por usuário: no mês corrente e no total."""
    period = month_period()
    usage = {i: {"ia_mes": 0, "ia_total": 0, "chat_mes": 0, "chat_total": 0} for i in ids}
    for model, month_key, total_key in ((AiUsage, "ia_mes", "ia_total"), (ChatUsage, "chat_mes", "chat_total")):
        for row in db.query(model).filter(model.user_id.in_(ids)).all():
            usage[row.user_id][total_key] += row.used
            if row.period == period:
                usage[row.user_id][month_key] = row.used
    return usage


def _row(u: User, usage: dict) -> dict:
    plan = plan_of(u)
    return {
        "id": u.id, "email": u.email, "name": u.name,
        "is_active": bool(u.is_active), "email_verified": bool(u.email_verified),
        "is_admin": is_admin(u), "admin_fixed": is_env_admin(u),  # fixo = vem de ADMIN_EMAILS, não se rebaixa pela tela
        "is_premium": bool(u.is_premium),
        "created_at": u.created_at.isoformat() if u.created_at else None,
        "last_login_at": u.last_login_at.isoformat() if u.last_login_at else None,
        "plan": plan.id, "plan_name": plan.nome,
        "plan_paid": u.plan or "free", "plan_granted": u.plan_granted,  # o que veio da assinatura e o liberado pelo admin
        # consumo: interpretações novas de IA e mensagens de chat; limites são os do plano efetivo
        **usage, "ia_limite": plan.geracoes_ia_mes, "chat_limite": plan.mensagens_chat_mes,
    }


def _get(db: Session, user_id: int) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado.")
    return user


@router.get("/admin/users")
def list_users(search: Optional[str] = None, filter: Optional[str] = Query(None, pattern="^(admin|premium|inativo)$"),
               page: int = Query(1, ge=1), page_size: int = Query(25, ge=1, le=PAGE_SIZE_MAX),
               db: Session = Depends(get_db), _=Depends(require_admin)):
    q = db.query(User)
    if search and search.strip():
        like = f"%{search.strip().lower()}%"
        q = q.filter(or_(func.lower(User.email).like(like), func.lower(func.coalesce(User.name, "")).like(like)))
    if filter == "premium":
        q = q.filter(User.is_premium.is_(True))
    elif filter == "inativo":
        q = q.filter(User.is_active.is_(False))
    elif filter == "admin":
        fixed = list(env_admin_emails())
        q = q.filter(or_(User.is_admin.is_(True), func.lower(User.email).in_(fixed) if fixed else False))
    total = q.count()
    users: List[User] = q.order_by(User.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
    usage = _usage(db, [u.id for u in users])
    return {"users": [_row(u, usage[u.id]) for u in users], "total": total, "page": page, "page_size": page_size}


@router.patch("/admin/users/{user_id}")
def update_user(user_id: int, patch: UserPatch, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = _get(db, user_id)
    data = patch.model_dump(exclude_unset=True)

    if data.get("is_admin") is False and is_env_admin(user):
        raise HTTPException(status_code=400, detail="Este administrador é fixo (ADMIN_EMAILS) e não pode ser rebaixado pela tela.")
    if user.id == admin.id and (data.get("is_admin") is False or data.get("is_active") is False):
        raise HTTPException(status_code=400, detail="Você não pode tirar o próprio acesso nem desativar a própria conta.")

    if "email" in data and data["email"] is not None:
        email = str(data["email"]).strip()
        clash = db.query(User).filter(func.lower(User.email) == email.lower(), User.id != user.id).first()
        if clash:
            raise HTTPException(status_code=400, detail="Já existe outro usuário com este e-mail.")
        if email.lower() in env_admin_emails() and email.lower() != (user.email or "").lower():
            raise HTTPException(status_code=400, detail="Este e-mail é reservado a um administrador fixo.")
        user.email = email
    if "name" in data:
        user.name = (data["name"] or "").strip() or None
    for field in ("is_active", "is_admin", "is_premium"):
        if data.get(field) is not None:
            setattr(user, field, bool(data[field]))
    if "plan_granted" in data:
        granted = data["plan_granted"] or "free"
        if granted not in PLANS:
            raise HTTPException(status_code=400, detail="Plano desconhecido.")
        user.plan_granted = None if granted == "free" else granted
    db.commit()
    db.refresh(user)
    return _row(user, _usage(db, [user.id])[user.id])


@router.delete("/admin/users/{user_id}")
def delete_user(user_id: int, db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    user = _get(db, user_id)
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="Você não pode excluir a própria conta por aqui.")
    if is_env_admin(user):
        raise HTTPException(status_code=400, detail="Este administrador é fixo (ADMIN_EMAILS) e não pode ser excluído pela tela.")
    # assinatura autorizada é cobrança recorrente no cartão: cancela no Mercado Pago antes de apagar a conta,
    # senão a cobrança continua e o aviso dela não encontra mais a assinatura aqui
    ativas = db.query(Subscription).filter(Subscription.user_id == user.id, Subscription.status == "authorized",
                                           Subscription.mp_preapproval_id.isnot(None)).all()
    for sub in ativas:
        try:
            mp.cancel_subscription(sub.mp_preapproval_id)
        except mp.MercadoPagoError:
            raise HTTPException(status_code=502, detail="Não consegui cancelar a assinatura no Mercado Pago. "
                                                        "A conta não foi excluída; tente de novo.")
    # apaga os dados ligados explicitamente (o SQLite local não aplica ON DELETE CASCADE)
    for model in (BirthChart, NumerologyPart, DailyGuidance, DailyEmailPref, PushSubscription, AiUsage, ChatUsage):
        db.query(model).filter(model.user_id == user.id).delete(synchronize_session=False)
    # o custo de IA continua nas contas do sistema, mas sem ligação com a pessoa
    db.query(AiCall).filter(AiCall.user_id == user.id).update({AiCall.user_id: None}, synchronize_session=False)
    db.delete(user)
    db.commit()
    return {"deleted": user_id}


@router.get("/admin/ai-usage")
def ai_usage(days: int = Query(30, ge=1, le=365), db: Session = Depends(get_db), admin: User = Depends(require_admin)):
    """Tokens e custo estimado da IA nos últimos `days` dias, por rota e por modelo (só administrador)."""
    return ai_tokens.summary(db, days)
