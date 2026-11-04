"""Dependências FastAPI compartilhadas pelas rotas (autenticação e rate limit)."""
from typing import Optional

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.core.config import settings
from app.core.database import get_db
from app.core.rate_limit import RateLimitExceeded, SlidingWindowLimiter
from app.models.database import User
from app.services import ai_access
from app.services.paywall import ensure_access
from app.services.plans import PLANS, at_least, plan_of

_llm_limiter = SlidingWindowLimiter(max_calls=settings.LLM_RATE_LIMIT_PER_MINUTE)


def require_account(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    """Exige usuário autenticado (401 caso contrário), pago ou não. Só para login, Planos e cobrança."""
    user = get_current_user(authorization, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def require_user(user: User = Depends(require_account)) -> User:
    """Exige usuário autenticado com acesso: administrador, premium ou assinante (402 para o plano gratuito)."""
    ensure_access(user)
    return user


def _limita_por_minuto(user: User, code: str) -> None:
    try:
        _llm_limiter.check(str(user.id))
    except RateLimitExceeded as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={"detail": "Muitas requisições. Aguarde um instante e tente novamente.", "code": code},
            headers={"Retry-After": str(exc.retry_after)},
        )


def llm_rate_limit(user: User = Depends(require_user)) -> None:
    """Limita chamadas a rotas que consomem LLM, por usuário."""
    _limita_por_minuto(user, "llm_rate_limited")


def chat_rate_limit(user: User = Depends(require_user)) -> None:
    """Mesmo limite por minuto, com código próprio para o chat (a tela pede para aguardar alguns segundos)."""
    _limita_por_minuto(user, "chat_rate_limited")


def llm_access(min_plan: str = "free", check_quota: bool = True):
    """Rota que gera interpretação com IA: exige o plano mínimo e, se `check_quota`, cota do mês (402 se faltar).

    Inclui o rate limit. Administradores valem Mestre; quem o administrador marcou como premium vale, no
    mínimo, Completo (ver plan_of). Rotas que devolvem texto salvo sem gastar IA usam `check_quota=False` e
    chamam `ai_access.ensure_generation()` só na hora de gerar.
    """
    async def dependency(request: Request, user: User = Depends(require_user), db: Session = Depends(get_db)) -> None:
        llm_rate_limit(user)
        if not at_least(plan_of(user).id, min_plan):
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail=f"Este recurso faz parte do plano {PLANS[min_plan].nome} ou superior. Assine em Planos.",
            )
        ai_access.open_ticket(db, user, request.url.path)
        if check_quota:
            ai_access.ensure_generation()

    return dependency


def env_admin_emails() -> set:
    return {e.strip().lower() for e in settings.ADMIN_EMAILS.split(",") if e.strip()}


def is_env_admin(user: User) -> bool:
    """Administrador fixo, definido em ADMIN_EMAILS (não pode ser rebaixado pela tela)."""
    return (user.email or "").lower() in env_admin_emails()


def is_admin(user: User) -> bool:
    """Administrador: e-mail em ADMIN_EMAILS ou marcado como admin pela tela de usuários."""
    return bool(getattr(user, "is_admin", False)) or is_env_admin(user)


def require_admin(user: User = Depends(require_account)) -> User:
    """Exige que o e-mail do usuário esteja em ADMIN_EMAILS (blog: aprovar rascunhos)."""
    if not is_admin(user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Acesso restrito.")
    return user
