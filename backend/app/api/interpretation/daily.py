from fastapi import APIRouter, Depends, HTTPException, Header, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from app.core.database import get_db
from app.models.database import BirthChart


router = APIRouter()


# ============================================================================
# INFORMAÇÕES DO DIA ATUAL - Endpoint
# ============================================================================

@router.get("/daily-info")
async def get_daily_info(
    latitude: Optional[float] = None,
    longitude: Optional[float] = None,
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db)
):
    """
    Retorna informações astrológicas do dia atual:
    - Data formatada
    - Fase lunar
    - Signo da Lua
    
    Todos os cálculos são feitos usando Swiss Ephemeris (biblioteca padrão).
    """
    try:
        from app.services.daily_info_calculator import get_daily_info
        
        # Tentar obter coordenadas do usuário autenticado
        user_lat = latitude
        user_lon = longitude
        
        if authorization:
            try:
                from app.api.auth import get_current_user
                current_user = get_current_user(authorization, db)
                if current_user:
                    # Tentar obter coordenadas do mapa astral
                    birth_chart = db.query(BirthChart).filter(
                        BirthChart.user_id == current_user.id,
                        BirthChart.is_primary == True
                    ).first()
                    
                    if birth_chart:
                        user_lat = birth_chart.latitude
                        user_lon = birth_chart.longitude
            except:
                pass  # Se não conseguir autenticar, usar coordenadas padrão
        
        # Usar coordenadas padrão (São Paulo) se não fornecidas
        if user_lat is None or user_lon is None:
            user_lat = -23.5505
            user_lon = -46.6333
        
        # Calcular informações do dia
        daily_info = get_daily_info(
            latitude=user_lat,
            longitude=user_lon
        )
        
        return daily_info
        
    except Exception as e:
        import traceback
        print(f"[ERROR] Erro ao calcular informações do dia: {e}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao calcular informações do dia: {str(e)}"
        )


# ============================================================================
# ORIENTAÇÃO DIÁRIA (astrologia + numerologia) - ver docs/PLANO-ORIENTACAO-DIARIA.md
# ============================================================================

from datetime import date as _date, timedelta as _timedelta
from pydantic import BaseModel
from app.api.dependencies import require_user
from app.models.database import DailyGuidance, User


def _primary_chart(db: Session, user: User) -> BirthChart:
    chart = db.query(BirthChart).filter(
        BirthChart.user_id == user.id, BirthChart.is_primary == True
    ).first()
    if not chart:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="Mapa astral não encontrado. Registre seu mapa astral primeiro.")
    return chart


def _parse_target(value: Optional[str]) -> _date:
    from app.services.daily_guidance_service import today_for
    if not value:
        return today_for()
    try:
        target = _date.fromisoformat(value)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="Data inválida. Use AAAA-MM-DD.")
    if abs((target - today_for()).days) > 366:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail="Data fora do intervalo permitido (1 ano).")
    return target


@router.get("/daily-guidance")
async def get_daily_guidance(date: Optional[str] = None,
                             user: User = Depends(require_user),
                             db: Session = Depends(get_db)):
    """Orientação do dia: ciclos pessoais, céu, temas pontuados e texto (IA validada ou modelo)."""
    from app.services.ai_provider_service import get_ai_provider
    from app.services import jev_service
    from app.services.daily_guidance_service import get_guidance

    chart = _primary_chart(db, user)
    provider = get_ai_provider()
    generate = provider.generate_text if provider and provider.is_available() else None
    try:
        return get_guidance(db, user.id, chart, _parse_target(date), generate,
                           verify=jev_service.check_daily_text if jev_service.enabled() else None)
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"[ERROR] Orientação diária: {e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Não foi possível calcular a orientação de hoje.")


@router.get("/daily-guidance/week")
async def get_daily_guidance_week(date: Optional[str] = None,
                                  user: User = Depends(require_user),
                                  db: Session = Depends(get_db)):
    """Notas dos próximos 7 dias por tema, para a visão semanal e os melhores dias."""
    from app.services.daily_guidance_service import week_overview

    chart = _primary_chart(db, user)
    try:
        return {"days": week_overview(chart, _parse_target(date))}
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] Semana da orientação diária: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Não foi possível calcular a semana.")


@router.get("/daily-guidance/calendar")
async def get_daily_guidance_calendar(days: int = Query(35, ge=7, le=60),
                                      user: User = Depends(require_user),
                                      db: Session = Depends(get_db)):
    """Notas por tema dos próximos `days` dias (até 60), para o calendário mensal."""
    from app.services.daily_guidance_service import today_for, week_overview

    chart = _primary_chart(db, user)
    try:
        return {"start": today_for().isoformat(), "days": week_overview(chart, today_for(), days)}
    except Exception as e:
        print(f"[ERROR] Calendário da orientação diária: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                            detail="Não foi possível calcular o calendário.")


class GuidanceFeedback(BaseModel):
    date: str
    helpful: bool


@router.post("/daily-guidance/feedback")
async def post_daily_guidance_feedback(body: GuidanceFeedback,
                                       user: User = Depends(require_user),
                                       db: Session = Depends(get_db)):
    """Registra se a leitura do dia foi útil (usado para calibrar pesos e textos)."""
    row = db.query(DailyGuidance).filter_by(user_id=user.id, date=_parse_target(body.date).isoformat()).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Leitura do dia não encontrada.")
    row.helpful = body.helpful
    db.commit()
    return {"ok": True}


# ============================================================================
# RESUMO DIÁRIO POR E-MAIL (opcional, desligado por padrão)
# ============================================================================

import hmac as _hmac
from fastapi import Query, Request
from fastapi.responses import HTMLResponse
from app.core.config import settings as _settings
from app.models.database import DailyEmailPref


class EmailPrefBody(BaseModel):
    enabled: bool


def _set_email_pref(db: Session, user_id: int, enabled: bool) -> None:
    pref = db.query(DailyEmailPref).filter_by(user_id=user_id).first()
    if pref:
        pref.enabled = enabled
    else:
        db.add(DailyEmailPref(user_id=user_id, enabled=enabled))
    db.commit()


@router.get("/daily-guidance/email")
async def get_daily_email_pref(user: User = Depends(require_user), db: Session = Depends(get_db)):
    pref = db.query(DailyEmailPref).filter_by(user_id=user.id).first()
    return {"enabled": bool(pref and pref.enabled)}


@router.put("/daily-guidance/email")
async def put_daily_email_pref(body: EmailPrefBody, user: User = Depends(require_user),
                               db: Session = Depends(get_db)):
    """Liga ou desliga o resumo da manhã por e-mail."""
    _set_email_pref(db, user.id, body.enabled)
    return {"enabled": body.enabled}


_PAGE = ("<!doctype html><html lang='pt-BR'><meta charset='utf-8'>"
         "<meta name='viewport' content='width=device-width,initial-scale=1'><title>CosmoAstral</title>"
         "<body style='font-family:Arial,sans-serif;max-width:480px;margin:15vh auto;padding:0 16px;"
         "text-align:center;color:#160F24'>{}</body></html>")


@router.get("/daily-guidance/email/unsubscribe", response_class=HTMLResponse)
async def unsubscribe_page(u: int = Query(...), t: str = Query(...)):
    """Página de confirmação (o GET não altera nada, para scanners de e-mail não descadastrarem sozinhos)."""
    from app.services.daily_email_service import valid_unsubscribe_token
    if not valid_unsubscribe_token(u, t):
        return HTMLResponse(_PAGE.format("<h1>Link inválido</h1>"), status_code=400)
    return HTMLResponse(_PAGE.format(
        "<h1>Parar de receber o resumo diário?</h1>"
        f"<form method='post' action='?u={u}&t={t}'><button style='padding:14px 22px;font-size:16px;"
        "border-radius:12px;border:0;background:#FF8904;font-weight:700'>Confirmar</button></form>"))


@router.post("/daily-guidance/email/unsubscribe", response_class=HTMLResponse)
async def unsubscribe(u: int = Query(...), t: str = Query(...), db: Session = Depends(get_db)):
    """Descadastro em um clique (também usado pelo cabeçalho List-Unsubscribe-Post)."""
    from app.services.daily_email_service import valid_unsubscribe_token
    if not valid_unsubscribe_token(u, t):
        return HTMLResponse(_PAGE.format("<h1>Link inválido</h1>"), status_code=400)
    _set_email_pref(db, u, False)
    return HTMLResponse(_PAGE.format("<h1>Pronto</h1><p>Você não receberá mais o resumo diário.</p>"))


@router.post("/daily-guidance/email/run")
async def run_daily_email_job(request: Request, db: Session = Depends(get_db)):
    """Chamado uma vez por dia pelo agendador (cabeçalho X-Cron-Secret)."""
    from app.services import jev_service
    from app.services.ai_provider_service import get_ai_provider
    from app.services.daily_email_service import run_daily_emails
    from app.services.daily_guidance_service import get_guidance, today_for
    from app.services.email_service import send_email

    if not _settings.CRON_SECRET:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Agendador não configurado.")
    if not _hmac.compare_digest(request.headers.get("x-cron-secret", ""), _settings.CRON_SECRET):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Não autorizado.")
    provider = get_ai_provider()
    generate = provider.generate_text if provider and provider.is_available() else None
    verify = jev_service.check_daily_text if jev_service.enabled() else None
    return run_daily_emails(
        db, today_for(),
        lambda d, uid, chart, day: get_guidance(d, uid, chart, day, generate, verify),
        send_email,
    )


# ============================================================================
# CÉU DE HOJE (público, sem login) - alimenta a página /ceu-de-hoje
# ============================================================================

_sky_cache: dict = {}


@router.get("/public/sky-today")
async def get_public_sky_today():
    """Posições, Lua, aspectos e número do dia. Mesmo resultado para todos; guardado por 30 minutos."""
    import time
    from app.services.public_sky import sky_today

    cached = _sky_cache.get("v")
    if cached and time.time() - cached[0] < 1800:
        return cached[1]
    try:
        data = sky_today()
    except Exception as e:
        print(f"[ERROR] Céu de hoje: {e}")
        if cached:
            return cached[1]  # melhor um céu de meia hora atrás do que erro
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Céu de hoje indisponível.")
    _sky_cache["v"] = (time.time(), data)
    return data


_moon_cache: dict = {}


@router.get("/public/moon-calendar")
async def get_public_moon_calendar():
    """Próximas fases e entradas da Lua nos signos (90 dias, horário de Brasília). Guardado por 6 horas."""
    import time
    from app.services.moon_calendar import moon_calendar

    cached = _moon_cache.get("v")
    if cached and time.time() - cached[0] < 6 * 3600:
        return cached[1]
    try:
        data = moon_calendar()
    except Exception as e:
        print(f"[ERROR] Calendário lunar: {e}")
        if cached:
            return cached[1]
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Calendário lunar indisponível.")
    _moon_cache["v"] = (time.time(), data)
    return data
