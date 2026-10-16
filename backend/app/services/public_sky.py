"""Céu de hoje (público, sem login): posições, fase da Lua, Lua fora de curso, aspectos e número do dia."""
from datetime import datetime, timezone
from itertools import combinations
from typing import Any, Dict, List

from app.services import ephemeris, numerology_cycles
from app.services.astrology_calculator import get_zodiac_sign

BODIES = [("Sol", "sun"), ("Lua", "moon"), ("Mercúrio", "mercury"), ("Vênus", "venus"), ("Marte", "mars"),
          ("Júpiter", "jupiter"), ("Saturno", "saturn"), ("Urano", "uranus"), ("Netuno", "neptune"),
          ("Plutão", "pluto")]
RETRO_NAMES = {"Mercúrio", "Vênus", "Marte", "Júpiter", "Saturno", "Urano", "Netuno", "Plutão"}
ASPECTS = [("conjunção", 0), ("sextil", 60), ("quadratura", 90), ("trígono", 120), ("oposição", 180)]
ORB = 6.0
MAX_ASPECTS = 12


def planet_positions(when: datetime) -> List[Dict[str, Any]]:
    """Posições geocêntricas tropicais pela Swiss Ephemeris (UTC)."""
    out = []
    for name, key in BODIES:
        lon = ephemeris.longitude(key, when)
        z = get_zodiac_sign(lon)
        out.append({"planet": name, "sign": z["sign"], "degree": int(z["degree"]),
                    "longitude": round(lon, 3),
                    "retrograde": name in RETRO_NAMES and ephemeris.is_retrograde(key, when)})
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
