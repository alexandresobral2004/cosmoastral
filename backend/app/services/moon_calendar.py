"""Calendário lunar público: próximas fases principais e entradas da Lua em cada signo (horário de Brasília)."""
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

from app.services import ephemeris
from app.services.astrology_calculator import ZODIAC_SIGNS

BRT = ZoneInfo("America/Sao_Paulo")
# Fase pela elongação Sol-Lua: 0° Nova, 90° Quarto Crescente, 180° Cheia, 270° Quarto Minguante.
PHASE_BY_QUADRANT = {0: "Lua Nova", 1: "Quarto Crescente", 2: "Lua Cheia", 3: "Quarto Minguante"}


def _to_brt(utc_naive: datetime) -> datetime:
    return utc_naive.replace(tzinfo=timezone.utc).astimezone(BRT)


def moon_sign_at(utc_naive: datetime) -> str:
    return ZODIAC_SIGNS[int(ephemeris.longitude("moon", utc_naive) // 30)]


def elongation(utc_naive: datetime) -> float:
    """Distância angular da Lua ao Sol, de 0 a 360 (cresce ~12° por dia)."""
    return (ephemeris.longitude("moon", utc_naive) - ephemeris.longitude("sun", utc_naive)) % 360


def next_phases(start_utc: datetime, days: int = 90, step_hours: int = 6) -> List[Dict[str, Any]]:
    """Instantes exatos das fases principais, achados pela Swiss Ephemeris (aproximação por bisseção até 1 min)."""
    out = []
    end = start_utc + timedelta(days=days)
    t = start_utc
    quadrant = int(elongation(t) // 90)
    while t < end:
        nxt = t + timedelta(hours=step_hours)
        q = int(elongation(nxt) // 90)
        if q != quadrant:
            lo, hi = t, nxt
            while (hi - lo) > timedelta(minutes=1):
                mid = lo + (hi - lo) / 2
                if int(elongation(mid) // 90) == quadrant:
                    lo = mid
                else:
                    hi = mid
            out.append({"phase": PHASE_BY_QUADRANT[q], "at": _to_brt(hi).isoformat(timespec="minutes"),
                        "moon_sign": moon_sign_at(hi)})
            quadrant = q
        t = nxt
    return out


def sign_passages(start_utc: datetime, days: int = 90, step_minutes: int = 30) -> List[Dict[str, Any]]:
    """Janelas em que a Lua fica em cada signo (a primeira começa antes de `start_utc`)."""
    passages = []
    t = start_utc
    end = start_utc + timedelta(days=days)
    current = moon_sign_at(t)
    enter = None  # a primeira janela não tem entrada conhecida dentro do período
    while t < end:
        nxt = t + timedelta(minutes=step_minutes)
        sign = moon_sign_at(nxt)
        if sign != current:
            lo, hi = t, nxt  # refina a virada para o minuto
            while (hi - lo) > timedelta(minutes=1):
                mid = lo + (hi - lo) / 2
                if moon_sign_at(mid) == current:
                    lo = mid
                else:
                    hi = mid
            change = hi
            passages.append({"sign": current, "enter": enter, "leave": _to_brt(change).isoformat(timespec="minutes")})
            enter = _to_brt(change).isoformat(timespec="minutes")
            current = sign
        t = nxt
    passages.append({"sign": current, "enter": enter, "leave": None})
    return passages


def moon_calendar(now_utc: datetime = None, days: int = 90) -> Dict[str, Any]:
    now_utc = now_utc or datetime.now(timezone.utc).replace(tzinfo=None)
    return {
        "generated_at": _to_brt(now_utc).isoformat(timespec="minutes"),
        "phases": next_phases(now_utc, days),
        "passages": sign_passages(now_utc, days),
        "current_sign": moon_sign_at(now_utc),
    }
