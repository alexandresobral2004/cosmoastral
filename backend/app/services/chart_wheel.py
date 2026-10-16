"""Dados para desenhar a roda do mapa natal (longitudes, casas e aspectos).

Fonte das posições: Swiss Ephemeris via kerykeion (mesma de calculate_birth_chart).
"""
from datetime import datetime, timedelta
from typing import Dict, List, Optional

from app.services import ephemeris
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


# Pontos extras do mapa, calculados direto pela Swiss Ephemeris
EXTRA_POINTS = {"true_node": "Nodo Norte", "chiron": "Quíron"}
ANGLE_KEYS = ("ascendant", "midheaven")  # só entram na grade de aspectos (pontos fixos)


def _deviation(lon1: float, lon2: float, exact: float) -> float:
    return abs(shortest_angular_distance(lon1, lon2) - exact)


def is_applying(first: str, second: str, exact: float, birth_utc: Optional[datetime],
                longitudes: Dict[str, float]) -> Optional[bool]:
    """True se o aspecto está se formando (aplicativo), False se está se desfazendo (separativo).

    Compara o desvio do ângulo exato agora e uma hora depois; os ângulos (Asc/MC) ficam parados.
    None quando não dá para calcular.
    """
    if birth_utc is None:
        return None
    later = birth_utc + timedelta(hours=1)
    try:
        def lon_after(key: str) -> float:
            return longitudes[key] if key in ANGLE_KEYS else ephemeris.longitude(key, later)
        before = _deviation(longitudes[first], longitudes[second], exact)
        after = _deviation(lon_after(first), lon_after(second), exact)
    except Exception:
        return None
    if abs(after - before) < 1e-9:
        return None
    return after < before


def find_aspects(longitudes: Dict[str, float], birth_utc: Optional[datetime] = None) -> List[Dict]:
    """Aspectos maiores entre todos os pares de corpos de `longitudes` (com A/S quando há `birth_utc`)."""
    keys = list(longitudes)
    aspects = []
    for i, first in enumerate(keys):
        for second in keys[i + 1:]:
            if first in ANGLE_KEYS and second in ANGLE_KEYS:
                continue  # Asc x MC não formam aspecto relevante
            distance = shortest_angular_distance(longitudes[first], longitudes[second])
            for name, exact, orb in ASPECT_TYPES:
                deviation = abs(distance - exact)
                if deviation <= orb:
                    aspects.append({
                        "planet1": first,
                        "planet2": second,
                        "type": name,
                        "orb": round(deviation, 2),
                        "applying": is_applying(first, second, exact, birth_utc, longitudes),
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


def _hms(hours: float) -> str:
    total = int(round(hours * 3600)) % 86400
    return f"{total // 3600:02d}:{(total % 3600) // 60:02d}:{total % 60:02d}"


def _coord(value: float, positive: str, negative: str) -> str:
    """Formato dos mapas impressos: 40w20'59 / 3s41'10."""
    letter = positive if value >= 0 else negative
    v = abs(value)
    deg = int(v)
    minutes = int((v - deg) * 60)
    seconds = int(round(((v - deg) * 60 - minutes) * 60))
    if seconds == 60:
        minutes, seconds = minutes + 1, 0
    return f"{deg}{letter}{minutes:02d}'{seconds:02d}"


def calculate_wheel_data(
    birth_date: datetime,
    birth_time: str,
    latitude: float,
    longitude: float,
    timezone_name: Optional[str] = None,
) -> Dict:
    """Longitudes reais, 12 cúspides, Ascendente, Meio do Céu, aspectos (com A/S) e cabeçalho do mapa."""
    kr = create_kr_instance(birth_date, birth_time, latitude, longitude, timezone_name)

    cusps = [float(getattr(kr, attr).abs_pos) for attr in HOUSE_ATTRS]
    asc = float(kr.ascendant.abs_pos)
    mc = float(kr.medium_coeli.abs_pos)

    try:
        birth_utc = datetime.fromisoformat(kr.iso_formatted_utc_datetime).replace(tzinfo=None)
    except Exception:
        birth_utc = None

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
            "retrograde": (ephemeris.speed(key, birth_utc) < 0 if birth_utc is not None
                           else bool(getattr(kr, key).model_dump().get("is_retrograde", False))),
        })

    if birth_utc is not None:  # Nodo Norte e Quíron pela Swiss Ephemeris
        for key, display in EXTRA_POINTS.items():
            lon = ephemeris.longitude(key, birth_utc)
            zodiac = get_zodiac_sign(lon)
            longitudes[key] = lon
            planets.append({
                "key": key,
                "name": display,
                "longitude": round(lon, 4),
                "sign": zodiac["sign"],
                "degree": min(round(zodiac["degree"], 2), 29.99),
                "house": house_of(lon, cusps),
                "retrograde": ephemeris.speed(key, birth_utc) < 0,
            })

    with_angles = dict(longitudes, ascendant=asc, midheaven=mc)

    meta = {
        "local_time": birth_time,
        "utc_time": birth_utc.strftime("%H:%M") if birth_utc else None,
        "sidereal_time": _hms(ephemeris.sidereal_time(birth_utc, longitude)) if birth_utc else None,
        "latitude": _coord(latitude, "n", "s"),
        "longitude": _coord(longitude, "e", "w"),
        "timezone": getattr(kr, "tz_str", None),
        "sun_sign": next((p["sign"] for p in planets if p["key"] == "sun"), None),
        "ascendant_sign": get_zodiac_sign(asc)["sign"],
    }

    return {
        "house_system": "Placidus",
        "ascendant": round(asc, 4),
        "midheaven": round(mc, 4),
        "houses": [round(c, 4) for c in cusps],
        "planets": planets,
        "aspects": find_aspects(with_angles, birth_utc),
        "meta": meta,
    }
