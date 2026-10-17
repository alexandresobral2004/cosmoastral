"""Horóscopo do blog (público) e controles do administrador."""
from typing import Any, Dict

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.dependencies import require_admin
from app.core.database import get_db
from app.models.database import Horoscope
from app.services.horoscope.constants import AREA_TITLES, AREAS, PERIOD_SLUGS, SIGN_BY_SLUG, SIGNS

router = APIRouter()


def _period(slug: str) -> str:
    period = PERIOD_SLUGS.get(slug)
    if not period:
        raise HTTPException(status_code=404, detail="Período não encontrado.")
    return period


def _latest_key(db: Session, period: str):
    return (db.query(Horoscope.period_key).filter(Horoscope.period == period, Horoscope.status == "PUBLICADO")
            .order_by(Horoscope.period_key.desc()).limit(1).scalar())


def _row(h: Horoscope) -> Dict[str, Any]:
    return {"sign": h.sign, "name": SIGN_BY_SLUG[h.sign], "period_label": h.period_label, "summary": h.summary,
            "tip": h.tip, "areas": [{"id": a, "title": AREA_TITLES[a], "text": h.areas[a]} for a in AREAS],
            "published_at": h.published_at.isoformat() if h.published_at else None}


@router.get("/public/horoscope/{periodo}")
def edition(periodo: str, db: Session = Depends(get_db)):
    """Edição mais recente do período, com o resumo dos 12 signos."""
    period = _period(periodo)
    key = _latest_key(db, period)
    if not key:
        return {"period": periodo, "label": None, "signs": []}
    rows = {h.sign: h for h in db.query(Horoscope).filter(Horoscope.period == period, Horoscope.period_key == key,
                                                           Horoscope.status == "PUBLICADO").all()}
    return {"period": periodo, "label": next(iter(rows.values())).period_label,
            "signs": [{"sign": s["slug"], "name": s["name"], "summary": rows[s["slug"]].summary}
                      for s in SIGNS if s["slug"] in rows]}


@router.get("/public/horoscope/{periodo}/{signo}")
def sign_edition(periodo: str, signo: str, db: Session = Depends(get_db)):
    period = _period(periodo)
    if signo not in SIGN_BY_SLUG:
        raise HTTPException(status_code=404, detail="Signo não encontrado.")
    h = (db.query(Horoscope).filter(Horoscope.period == period, Horoscope.sign == signo, Horoscope.status == "PUBLICADO")
         .order_by(Horoscope.period_key.desc()).first())
    if not h:
        raise HTTPException(status_code=404, detail="Horóscopo ainda não publicado.")
    return _row(h)


@router.post("/admin/horoscope/run")
def run_now(db: Session = Depends(get_db), _=Depends(require_admin)):
    """Roda a rotina agora (gera só o que falta). Útil depois de um deploy ou de uma falha da IA."""
    from app.services import jev_service
    from app.services.ai_provider_service import get_ai_provider
    from app.services.daily_guidance_service import today_for
    from app.services.horoscope import pipeline

    provider = get_ai_provider()
    generate = provider.generate_text if provider and provider.is_available() else None
    verify = jev_service.check_horoscope
    return {"results": pipeline.run_all(db, today_for(), generate, verify), "ai": generate is not None,
            "jev": jev_service.enabled()}


@router.post("/admin/horoscope/{item_id}/publish")
def publish(item_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    """Aprovação humana de um rascunho (o Jev não aprovou ou estava fora do ar)."""
    h = db.get(Horoscope, item_id)
    if not h:
        raise HTTPException(status_code=404, detail="Edição não encontrada.")
    h.status = "PUBLICADO"
    db.commit()
    return {"id": h.id, "status": h.status}


@router.post("/admin/horoscope/{item_id}/unpublish")
def unpublish(item_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    h = db.get(Horoscope, item_id)
    if not h:
        raise HTTPException(status_code=404, detail="Edição não encontrada.")
    h.status = "DESPUBLICADO"
    db.commit()
    return {"id": h.id, "status": h.status}


@router.get("/admin/horoscope")
def list_admin(period: str = "diario", db: Session = Depends(get_db), _=Depends(require_admin)):
    """Edições mais recentes (todas, inclusive despublicadas) para o administrador conferir."""
    p = _period(period)
    rows = (db.query(Horoscope).filter(Horoscope.period == p).order_by(Horoscope.id.desc()).limit(36).all())
    return {"items": [{"id": h.id, "sign": h.sign, "key": h.period_key, "status": h.status,
                       "generated_by": h.generated_by, "jev_checked": bool(h.jev_checked), "summary": h.summary}
                      for h in rows], "total": db.query(func.count(Horoscope.id)).filter(Horoscope.period == p).scalar()}
