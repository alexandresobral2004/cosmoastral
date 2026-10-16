from fastapi import APIRouter, Depends, HTTPException, Header, status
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
