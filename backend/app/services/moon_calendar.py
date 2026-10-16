"""Calendário lunar público: próximas fases principais e entradas da Lua em cada signo (horário de Brasília)."""
import math
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List
from zoneinfo import ZoneInfo

import ephem

from app.services.astrology_calculator import ZODIAC_SIGNS

BRT = ZoneInfo("America/Sao_Paulo")
PHASES = [("Lua Nova", ephem.next_new_moon), ("Quarto Crescente", ephem.next_first_quarter_moon),
          ("Lua Cheia", ephem.next_full_moon), ("Quarto Minguante", ephem.next_last_quarter_moon)]


def _to_brt(utc_naive: datetime) -> datetime:
    return utc_naive.replace(tzinfo=timezone.utc).astimezone(BRT)


def moon_sign_at(utc_naive: datetime) -> str:
    moon = ephem.Moon()
    moon.compute(utc_naive.strftime("%Y/%m/%d %H:%M:%S"))
    lon = (float(ephem.Ecliptic(moon).lon) * 180.0 / math.pi) % 360
    return ZODIAC_SIGNS[int(lon // 30)]


def next_phases(start_utc: datetime, days: int = 90) -> List[Dict[str, Any]]:
    end = start_utc + timedelta(days=days)
    out = []
    for name, fn in PHASES:
        cursor = ephem.Date(start_utc.strftime("%Y/%m/%d %H:%M:%S"))
        while True:
            d = ephem.Date(fn(cursor)).datetime()
            if d > end:
                break
            out.append({"phase": name, "at": _to_brt(d).isoformat(timespec="minutes"),
                        "moon_sign": moon_sign_at(d)})
            cursor = ephem.Date(d + timedelta(hours=1))
    out.sort(key=lambda x: x["at"])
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
