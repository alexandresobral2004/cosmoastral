"""Céu de hoje (público, sem login): posições, fase da Lua, Lua fora de curso, aspectos e número do dia."""
import math
from datetime import datetime, timezone
from itertools import combinations
from typing import Any, Dict, List

import ephem

from app.services import numerology_cycles
from app.services.astrology_calculator import get_zodiac_sign
from app.services.retrograde import is_retrograde

BODIES = [("Sol", ephem.Sun), ("Lua", ephem.Moon), ("Mercúrio", ephem.Mercury), ("Vênus", ephem.Venus),
          ("Marte", ephem.Mars), ("Júpiter", ephem.Jupiter), ("Saturno", ephem.Saturn),
          ("Urano", ephem.Uranus), ("Netuno", ephem.Neptune), ("Plutão", ephem.Pluto)]
RETRO_KEYS = {"Mercúrio": "mercury", "Vênus": "venus", "Marte": "mars", "Júpiter": "jupiter", "Saturno": "saturn",
               "Urano": "uranus", "Netuno": "neptune", "Plutão": "pluto"}
ASPECTS = [("conjunção", 0), ("sextil", 60), ("quadratura", 90), ("trígono", 120), ("oposição", 180)]
ORB = 6.0
MAX_ASPECTS = 12


def planet_positions(when: datetime) -> List[Dict[str, Any]]:
    """Posições geocêntricas em longitude eclíptica (UTC)."""
    out = []
    stamp = when.strftime("%Y/%m/%d %H:%M:%S")
    for name, cls in BODIES:
        body = cls()
        body.compute(stamp)
        lon = (float(ephem.Ecliptic(body).lon) * 180.0 / math.pi) % 360
        z = get_zodiac_sign(lon)
        retro = False
        if name in RETRO_KEYS:
            try:
                retro = is_retrograde(RETRO_KEYS[name], when)
            except Exception:
                retro = False
        out.append({"planet": name, "sign": z["sign"], "degree": int(z["degree"]),
                    "longitude": round(lon, 3), "retrograde": retro})
    return out


def find_aspects(positions: List[Dict[str, Any]], orb: float = ORB) -> List[Dict[str, Any]]:
    found = []
    for a, b in combinations(positions, 2):
        diff = abs(a["longitude"] - b["longitude"]) % 360
        angle = min(diff, 360 - diff)
        for name, exact in ASPECTS:
            gap = abs(angle - exact)
            if gap <= orb:
                found.append({"a": a["planet"], "b": b["planet"], "aspect": name, "orb": round(gap, 2)})
                break
    found.sort(key=lambda x: x["orb"])
    return found[:MAX_ASPECTS]


def sky_today(now: datetime = None) -> Dict[str, Any]:
    from app.services.daily_info_calculator import get_daily_info
    from app.services.moon_void_calculator import calculate_moon_void_of_course

    now = now or datetime.now(timezone.utc).replace(tzinfo=None)
    positions = planet_positions(now)
    info = get_daily_info(target_date=now)
    try:
        void = calculate_moon_void_of_course(check_date=now, latitude=-23.5505, longitude=-46.6333)
        ends = void.get("void_end")
        voc = {"active": bool(void.get("is_void")), "ends_at_utc": ends.strftime("%H:%M") if ends else None}
    except Exception:
        voc = {"active": False, "ends_at_utc": None}
    univ = numerology_cycles.universal_day(now.date())
    return {
        "date": now.date().isoformat(),
        "generated_at": now.isoformat(timespec="minutes"),
        "positions": positions,
        "moon": {"sign": info.get("moon_sign"), "phase": info.get("moon_phase")},
        "void_of_course": voc,
        "aspects": find_aspects(positions),
        "universal_day": univ["number"],
        "mercury_retrograde": next(p["retrograde"] for p in positions if p["planet"] == "Mercúrio"),
    }
