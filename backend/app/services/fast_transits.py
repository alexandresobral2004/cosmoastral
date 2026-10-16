"""
Trânsitos rápidos (Sol, Lua, Mercúrio, Vênus, Marte) sobre o mapa natal, no dia.

Complementa `transits_calculator`, que só cobre os planetas lentos. Orbes curtos porque estes
astros andam depressa; a força vem do orbe real (distância ao aspecto exato).
"""
import math
from datetime import date, datetime, time
from typing import Any, Dict, List

import ephem

from app.services.retrograde import _longitude  # longitude eclíptica geocêntrica em graus

TRANSIT_BODIES = {"Sol": ("sun", ephem.Sun), "Lua": ("moon", ephem.Moon), "Mercúrio": ("mercury", ephem.Mercury),
                  "Vênus": ("venus", ephem.Venus), "Marte": ("mars", ephem.Mars)}
MAX_ORB = {"Sol": 4.0, "Lua": 3.0, "Mercúrio": 3.0, "Vênus": 3.0, "Marte": 3.0}
ASPECTS = [("conjunção", 0), ("sextil", 60), ("quadratura", 90), ("trígono", 120), ("oposição", 180)]
NATAL_POINTS = {"Sol": "sun", "Lua": "moon", "Mercúrio": "mercury", "Vênus": "venus", "Marte": "mars",
                "Júpiter": "jupiter", "Saturno": "saturn", "Ascendente": "ascendant"}
MAX_RESULTS = 6
NOON_UTC_HOUR = 15  # meio-dia em Brasília


def transit_longitudes(target: date) -> Dict[str, float]:
    when = datetime.combine(target, time(NOON_UTC_HOUR, 0))
    out = {}
    for name, (_, cls) in TRANSIT_BODIES.items():
        body = cls()
        body.compute(when.strftime("%Y/%m/%d %H:%M:%S"))
        out[name] = (float(ephem.Ecliptic(body).lon) * 180.0 / math.pi) % 360
    return out


def aspects_to_natal(transit: Dict[str, float], natal: Dict[str, float],
                     limit: int = MAX_RESULTS) -> List[Dict[str, Any]]:
    """Aspectos entre os trânsitos rápidos e os pontos natais, dos mais exatos para os mais largos."""
    found = []
    for tname, tlon in transit.items():
        for nname, key in NATAL_POINTS.items():
            if key not in natal:
                continue
            diff = abs(tlon - natal[key]) % 360
            angle = min(diff, 360 - diff)
            for aname, exact in ASPECTS:
                gap = abs(angle - exact)
                if gap <= MAX_ORB[tname]:
                    found.append({"planet": tname, "aspect_type": aname, "natal_point": nname,
                                  "orb": round(gap, 2), "max_orb": MAX_ORB[tname]})
                    break
    found.sort(key=lambda x: x["orb"] / x["max_orb"])
    return found[:limit]


def natal_longitudes(birth_chart) -> Dict[str, float]:
    """Longitudes natais da fonte única (mesmo cache usado pelos trânsitos lentos)."""
    from app.services.astrology_calculator import calculate_birth_chart
    from app.services.chart_data_cache import get_or_calculate_chart
    chart = get_or_calculate_chart(
        birth_date=birth_chart.birth_date, birth_time=birth_chart.birth_time,
        latitude=birth_chart.latitude, longitude=birth_chart.longitude,
        calculate_func=calculate_birth_chart)
    return dict(chart.get("_source_longitudes", {}))


def fast_transits(birth_chart, target: date) -> List[Dict[str, Any]]:
    return aspects_to_natal(transit_longitudes(target), natal_longitudes(birth_chart))
