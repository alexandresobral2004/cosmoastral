"""Notificações push (Web Push com VAPID): envio e a orientação do dia em notificação."""
from datetime import date
from typing import Any, Callable, Dict, Optional
import json
import re

from app.core.config import settings

BODY_LIMIT = 140
DASHBOARD_URL = "/dashboard?source=push"


def enabled() -> bool:
    return bool(settings.VAPID_PUBLIC_KEY and settings.VAPID_PRIVATE_KEY)


def build_payload(name: Optional[str], guidance: Dict[str, Any]) -> Dict[str, str]:
    """Título e corpo curtos: a primeira frase do clima do dia, sem cortar no meio."""
    clima = (guidance.get("texto", {}).get("clima") or "").strip()
    first = re.split(r"(?<=[.!?])\s+", clima)[0] if clima else "Veja a sua orientação de hoje."
    if len(first) > BODY_LIMIT:
        first = first[:BODY_LIMIT - 1].rsplit(" ", 1)[0].rstrip(",;:.") + "…"
    first_name = (name or "").split(" ")[0]
    return {"title": f"Bom dia{', ' + first_name if first_name else ''}!", "body": first,
            "url": DASHBOARD_URL, "tag": "orientacao-do-dia"}


def send_web_push(subscription: Dict[str, Any], payload: Dict[str, str]) -> str:
    """'ok', 'gone' (aparelho não existe mais: apagar) ou 'error'."""
    from pywebpush import WebPushException, webpush

    try:
        webpush(subscription_info=subscription, data=json.dumps(payload), vapid_private_key=settings.VAPID_PRIVATE_KEY,
                vapid_claims={"sub": settings.VAPID_SUBJECT}, ttl=60 * 60 * 12)
        return "ok"
    except WebPushException as e:
        status = getattr(getattr(e, "response", None), "status_code", None)
        if status in (404, 410):
            return "gone"
        print(f"[PUSH] Falha ({status}): {type(e).__name__}")
        return "error"
    except Exception as e:
        print(f"[PUSH] Erro: {type(e).__name__}: {e}")
        return "error"


def run_daily_push(db, today: date, get_guidance: Callable, send: Callable = send_web_push,
                   limit: int = 1000) -> Dict[str, int]:
    """Envia a orientação do dia a cada aparelho cadastrado que ainda não recebeu hoje."""
    from app.models.database import BirthChart, PushSubscription, User

    iso = today.isoformat()
    subs = (db.query(PushSubscription)
            .filter((PushSubscription.last_sent == None) | (PushSubscription.last_sent != iso))  # noqa: E711
            .limit(limit).all())
    result = {"sent": 0, "failed": 0, "removed": 0, "skipped": 0}
    cache: Dict[int, Optional[Dict[str, str]]] = {}
    for sub in subs:
        if sub.user_id not in cache:
            user = db.query(User).filter_by(id=sub.user_id).first()
            chart = db.query(BirthChart).filter_by(user_id=sub.user_id, is_primary=True).first()
            try:
                cache[sub.user_id] = (build_payload(user.name, get_guidance(db, user.id, chart, today))
                                      if user and user.is_active and chart else None)
            except Exception as e:  # um usuário com erro não derruba os demais
                print(f"[PUSH] Erro para o usuário {sub.user_id}: {type(e).__name__}: {e}")
                cache[sub.user_id] = None
        payload = cache[sub.user_id]
        if payload is None:
            result["skipped"] += 1
            continue
        outcome = send({"endpoint": sub.endpoint, "keys": {"p256dh": sub.p256dh, "auth": sub.auth}}, payload)
        if outcome == "ok":
            sub.last_sent = iso
            result["sent"] += 1
        elif outcome == "gone":
            db.delete(sub)
            result["removed"] += 1
        else:
            result["failed"] += 1
        db.commit()
    return result
