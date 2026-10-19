"""Acesso pago à IA: plano mínimo da rota e cota mensal de gerações.

Uma "geração" é uma interpretação escrita de fato pela IA. Texto salvo no banco e resposta do cache
não gastam cota. Cada requisição gasta no máximo uma, mesmo que chame a IA várias vezes.
A rota declara o plano mínimo (`llm_access` em app/api/dependencies.py); o gasto acontece no provedor,
porque só ele sabe se a IA foi chamada de verdade.
"""
from contextvars import ContextVar
from dataclasses import dataclass
from typing import Optional

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.database import AiUsage, Subscription
from app.services import ai_tokens
from app.services.ai_provider_service import AIProviderService
from app.services.chat_service import month_period
from app.services.plans import plan_of, quota_for


@dataclass
class Ticket:
    """Autorização de uma requisição para gastar uma geração do usuário."""
    user_id: int
    plan_name: str
    limit: int
    used: int
    charged: bool = False


_ticket: ContextVar[Optional[Ticket]] = ContextVar("ai_ticket", default=None)


def open_ticket(db: Session, user, feature: str = "outro") -> None:
    ai_tokens.set_scope(user.id, feature)
    _ticket.set(Ticket(user.id, plan_of(user).nome, generations_limit(db, user), generations_used(db, user.id)))


def ensure_generation() -> None:
    """402 se o usuário já gastou as gerações do mês. Chame antes de gerar; texto salvo não passa por aqui."""
    ticket = _ticket.get()
    if ticket and ticket.used >= ticket.limit:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail=f"Você usou as {ticket.limit} interpretações do mês no plano {ticket.plan_name}. "
                   "Assine ou troque de plano em Planos para continuar.",
        )


def generations_limit(db: Session, user) -> int:
    sub = (db.query(Subscription).filter(Subscription.user_id == user.id, Subscription.status == "authorized")
           .order_by(Subscription.id.desc()).first())
    return quota_for(plan_of(user), sub.authorized_at if sub else None)["geracoes_ia_mes"]


def generations_used(db: Session, user_id: int) -> int:
    usage = db.query(AiUsage).filter_by(user_id=user_id, period=month_period()).first()
    return usage.used if usage else 0


def _charge(user_id: int) -> None:
    from app.core.database import SessionLocal

    with SessionLocal() as db:
        usage = db.query(AiUsage).filter_by(user_id=user_id, period=month_period()).first()
        if usage:
            usage.used += 1
        else:
            db.add(AiUsage(user_id=user_id, period=month_period(), used=1))
        db.commit()


class MeteredProvider(AIProviderService):
    """Mesma interface do provedor real; a primeira chamada de cada requisição gasta uma geração.

    Fica por dentro do cache: resposta em cache nunca chega aqui, então não gasta.
    """

    def __init__(self, inner: AIProviderService):
        self._inner = inner

    def generate_text(self, system_prompt: str, user_prompt: str, temperature: float = 0.7,
                      max_tokens: int = 2000, **kwargs) -> str:
        text = self._inner.generate_text(system_prompt, user_prompt, temperature, max_tokens, **kwargs)
        ticket = _ticket.get()
        if text and ticket and not ticket.charged:
            ticket.charged = True
            _charge(ticket.user_id)
        return text

    def is_available(self) -> bool:
        return self._inner.is_available()

    def get_provider_name(self) -> str:
        return self._inner.get_provider_name()

    @property
    def model_name(self) -> str:
        return self._inner.model_name
