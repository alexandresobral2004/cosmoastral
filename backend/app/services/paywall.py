"""Acesso ao sistema: só administradores, usuários marcados como premium e assinantes de plano pago usam as funções.

Quem está no plano gratuito (ou com a assinatura vencida) pode entrar, ver Planos e assinar, mas não usa o resto.
"""
import logging

from fastapi import HTTPException, status

from app.core.config import settings
from app.services.plans import is_paid, plan_of

logger = logging.getLogger(__name__)

PAYWALL_DETAIL = "Assine um plano em Planos para usar o sistema."


def has_access(user) -> bool:
    """Administrador (marcado ou fixo em ADMIN_EMAILS), premium (vale, no mínimo, Completo) ou plano pago em vigor."""
    fixed_admins = {e.strip().lower() for e in settings.ADMIN_EMAILS.split(",") if e.strip()}
    if (getattr(user, "email", "") or "").lower() in fixed_admins:
        return True
    return is_paid(plan_of(user).id)


def ensure_access(user) -> None:
    """402 se o usuário não tem acesso; o aviso vai para o log com o id, nunca com o e-mail."""
    if not has_access(user):
        logger.info("[paywall] usuário %s bloqueado: plano gratuito sem premium", getattr(user, "id", "?"))
        raise HTTPException(status_code=status.HTTP_402_PAYMENT_REQUIRED, detail=PAYWALL_DETAIL)
