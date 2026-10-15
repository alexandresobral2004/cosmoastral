"""Dados para desenhar a roda do mapa natal (longitudes, casas e aspectos).

Fonte das posições: Swiss Ephemeris via kerykeion (mesma de calculate_birth_chart).
"""
from datetime import datetime
from typing import Dict, List, Optional

from app.services.swiss_ephemeris_calculator import (
    PLANET_DISPLAY_NAMES,
    create_kr_instance,
    get_planet_position,
    get_zodiac_sign,
    shortest_angular_distance,
)

HOUSE_ATTRS = [
    "first_house", "second_house", "third_house", "fourth_house",
    "fifth_house", "sixth_house", "seventh_house", "eighth_house",
    "ninth_house", "tenth_house", "eleventh_house", "twelfth_house",
]

# (nome, ângulo exato, orbe em graus)
ASPECT_TYPES = [
    ("conjunction", 0.0, 8.0),
    ("sextile", 60.0, 4.0),
    ("square", 90.0, 6.0),
    ("trine", 120.0, 6.0),
    ("opposition", 180.0, 8.0),
]


def find_aspects(longitudes: Dict[str, float]) -> List[Dict]:
    """Aspectos maiores entre todos os pares de corpos de `longitudes`."""
    keys = list(longitudes)
    aspects = []
    for i, first in enumerate(keys):
        for second in keys[i + 1:]:
            distance = shortest_angular_distance(longitudes[first], longitudes[second])
            for name, exact, orb in ASPECT_TYPES:
                deviation = abs(distance - exact)
                if deviation <= orb:
                    aspects.append({
                        "planet1": first,
                        "planet2": second,
                        "type": name,
                        "orb": round(deviation, 2),
                    })
                    break
    return aspects


def house_of(longitude: float, cusps: List[float]) -> int:
    """Casa (1-12) em que a longitude cai, dadas as 12 cúspides em ordem."""
    for i in range(12):
        start = cusps[i]
        end = cusps[(i + 1) % 12]
        span = (end - start) % 360
        if (longitude - start) % 360 < span:
            return i + 1
    return 1


def calculate_wheel_data(
    birth_date: datetime,
    birth_time: str,
    latitude: float,
    longitude: float,
    timezone_name: Optional[str] = None,
) -> Dict:
    """Longitudes reais, 12 cúspides, Ascendente, Meio do Céu e aspectos."""
    kr = create_kr_instance(birth_date, birth_time, latitude, longitude, timezone_name)

    cusps = [float(getattr(kr, attr).abs_pos) for attr in HOUSE_ATTRS]
    asc = float(kr.ascendant.abs_pos)
    mc = float(kr.medium_coeli.abs_pos)

    longitudes: Dict[str, float] = {}
    planets = []
    for key, display in PLANET_DISPLAY_NAMES.items():
        pos = get_planet_position(kr, key)
        lon = pos["longitude"]
        longitudes[key] = lon
        planets.append({
            "key": key,
            "name": display,
            "longitude": round(lon, 4),
            "sign": get_zodiac_sign(lon)["sign"],
            "degree": min(round(pos["position"], 2), 29.99),
            "house": house_of(lon, cusps),
            "retrograde": bool(getattr(kr, key).model_dump().get("is_retrograde", False)),
        })

    return {
        "house_system": "Placidus",
        "ascendant": round(asc, 4),
        "midheaven": round(mc, 4),
        "houses": [round(c, 4) for c in cusps],
        "planets": planets,
        "aspects": find_aspects(longitudes),
    }
