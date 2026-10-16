"""Retrogradação de planetas: a longitude eclíptica geocêntrica diminui de um dia para o outro."""
from datetime import datetime, timedelta

import ephem

_BODIES = {"mercury": ephem.Mercury, "venus": ephem.Venus, "mars": ephem.Mars,
           "jupiter": ephem.Jupiter, "saturn": ephem.Saturn,
           "uranus": ephem.Uranus, "neptune": ephem.Neptune, "pluto": ephem.Pluto}


def _longitude(body_name: str, when: datetime) -> float:
    body = _BODIES[body_name]()
    body.compute(when.strftime("%Y/%m/%d %H:%M:%S"))
    return float(ephem.Ecliptic(body).lon) * 180.0 / 3.141592653589793


def is_retrograde(body_name: str, when: datetime) -> bool:
    """True se o planeta anda para trás (em relação à véspera) no instante `when` (UTC)."""
    before = _longitude(body_name, when - timedelta(hours=12))
    after = _longitude(body_name, when + timedelta(hours=12))
    delta = (after - before + 540) % 360 - 180  # diferença com a virada 360 -> 0
    return delta < 0
