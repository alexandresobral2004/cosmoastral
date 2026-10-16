"""Notificações push: chave pública, cadastro e remoção do aparelho do usuário logado."""
from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.dependencies import require_user
from app.core.database import get_db
from app.models.database import PushSubscription, User
from app.services import push_service

router = APIRouter()

MAX_DEVICES_PER_USER = 10


class Keys(BaseModel):
    p256dh: str = Field(min_length=10, max_length=255)
    auth: str = Field(min_length=6, max_length=64)


class SubscriptionBody(BaseModel):
    endpoint: str = Field(min_length=20, max_length=2000)
    keys: Keys


class EndpointBody(BaseModel):
    endpoint: str = Field(min_length=20, max_length=2000)


@router.get("/push/public-key")
def public_key():
    """Chave pública VAPID, que o navegador usa para criar a inscrição. 503 se o push não está configurado."""
    if not push_service.enabled():
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Notificações indisponíveis.")
    from app.core.config import settings
    return {"key": settings.VAPID_PUBLIC_KEY}


@router.post("/push/subscribe")
def subscribe(body: SubscriptionBody, user_agent: str = Header(default=""), user: User = Depends(require_user),
              db: Session = Depends(get_db)):
    """Cadastra (ou atualiza) o aparelho. Repetir a chamada é seguro."""
    if not body.endpoint.startswith("https://"):
        raise HTTPException(status_code=422, detail="Endpoint inválido.")
    sub = db.query(PushSubscription).filter_by(endpoint=body.endpoint).first()
    if sub:
        sub.user_id, sub.p256dh, sub.auth = user.id, body.keys.p256dh, body.keys.auth
    else:
        count = db.query(PushSubscription).filter_by(user_id=user.id).count()
        if count >= MAX_DEVICES_PER_USER:
            oldest = db.query(PushSubscription).filter_by(user_id=user.id).order_by(PushSubscription.id).first()
            db.delete(oldest)
        db.add(PushSubscription(user_id=user.id, endpoint=body.endpoint, p256dh=body.keys.p256dh,
                                auth=body.keys.auth, user_agent=user_agent[:255] or None))
    db.commit()
    return {"subscribed": True}


@router.post("/push/unsubscribe")
def unsubscribe(body: EndpointBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    sub = db.query(PushSubscription).filter_by(endpoint=body.endpoint, user_id=user.id).first()
    if sub:
        db.delete(sub)
        db.commit()
    return {"subscribed": False}
