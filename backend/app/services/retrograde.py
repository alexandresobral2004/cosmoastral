"""Retrogradação pela velocidade em longitude da Swiss Ephemeris (negativa = retrógrado)."""
from datetime import datetime

from app.services import ephemeris

RETROGRADE_BODIES = {"mercury", "venus", "mars", "jupiter", "saturn", "uranus", "neptune", "pluto"}


def is_retrograde(body_name: str, when: datetime) -> bool:
    """True se o planeta anda para trás no instante `when` (UTC). Sol e Lua nunca retrogradam."""
    if body_name not in RETROGRADE_BODIES:
        raise KeyError(body_name)
    return ephemeris.is_retrograde(body_name, when)
