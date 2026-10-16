"""
Posições planetárias pela Swiss Ephemeris (pyswisseph): geocêntricas, zodíaco tropical, equinócio da data.

É o único ponto de cálculo de longitude para trânsitos, céu do dia, retrogradação e calendário lunar.
Usa os arquivos de efemérides que acompanham o kerykeion quando existem; sem eles, a própria Swiss
Ephemeris cai no modo Moshier (precisão de frações de segundo de arco para os planetas).
"""
import os
from datetime import datetime
from typing import Dict

import swisseph as swe

BODIES: Dict[str, int] = {
    "sun": swe.SUN, "moon": swe.MOON, "mercury": swe.MERCURY, "venus": swe.VENUS, "mars": swe.MARS,
    "jupiter": swe.JUPITER, "saturn": swe.SATURN, "uranus": swe.URANUS, "neptune": swe.NEPTUNE,
    "pluto": swe.PLUTO,
    "chiron": swe.CHIRON, "mean_node": swe.MEAN_NODE, "true_node": swe.TRUE_NODE,
}

try:  # arquivos de efemérides do kerykeion (mais precisos que o modo Moshier)
    import kerykeion
    _path = os.path.join(os.path.dirname(kerykeion.__file__), "sweph")
    if os.path.isdir(_path):
        swe.set_ephe_path(_path)
except Exception:  # pragma: no cover - sem kerykeion, segue no modo Moshier
    pass

_FLAGS = swe.FLG_SWIEPH | swe.FLG_SPEED


def julian_day(when_utc: datetime) -> float:
    return swe.julday(when_utc.year, when_utc.month, when_utc.day,
                      when_utc.hour + when_utc.minute / 60 + when_utc.second / 3600)


def _calc(body: str, when_utc: datetime):
    if body not in BODIES:
        raise ValueError(f"Corpo desconhecido: {body}")
    return swe.calc_ut(julian_day(when_utc), BODIES[body], _FLAGS)[0]


def longitude(body: str, when_utc: datetime) -> float:
    """Longitude eclíptica geocêntrica, tropical, de 0 a 360 (UTC)."""
    return _calc(body, when_utc)[0] % 360


def speed(body: str, when_utc: datetime) -> float:
    """Velocidade em longitude, em graus por dia (negativa = retrógrado)."""
    return _calc(body, when_utc)[3]


def is_retrograde(body: str, when_utc: datetime) -> bool:
    return speed(body, when_utc) < 0


def houses(when_utc: datetime, latitude: float, longitude: float, system: bytes = b"P"):
    """Cúspides das 12 casas e (Ascendente, Meio do Céu). Padrão: Placidus. Graus; longitude leste positiva."""
    cusps, ascmc = swe.houses(julian_day(when_utc), latitude, longitude, system)
    return list(cusps), ascmc[0] % 360, ascmc[1] % 360


def ascendant(when_utc: datetime, latitude: float, longitude: float) -> float:
    return houses(when_utc, latitude, longitude)[1]


def midheaven(when_utc: datetime, latitude: float, longitude: float) -> float:
    return houses(when_utc, latitude, longitude)[2]


def sidereal_time(when_utc: datetime, longitude: float) -> float:
    """Tempo sideral local, em horas (0 a 24). Longitude em graus, leste positiva."""
    return (swe.sidtime(julian_day(when_utc)) + longitude / 15.0) % 24
