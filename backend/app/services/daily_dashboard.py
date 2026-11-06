"""
Blocos do painel "Cosmos" derivados da orientação do dia: energia, Lua, áreas e planetas.

Não entra no texto da IA nem no hash da leitura: é só uma visão calculada a partir dos temas
e do céu que a leitura já tem. A parte pura (`dashboard_block`) não faz I/O; a coleta dos
planetas (`collect_planets`) usa as efemérides e falha sem derrubar a leitura.
"""
import logging
from datetime import date, datetime, time
from typing import Any, Dict, List

from app.services import daily_scoring

logger = logging.getLogger(__name__)

# Área do painel -> temas de origem (média quando há mais de um).
AREA_THEMES = {"amor": ("amor",), "carreira": ("trabalho", "dinheiro"), "saude": ("energia",),
               "familia": ("emocao",)}
DASHBOARD_PLANETS = ("Mercúrio", "Vênus", "Marte", "Júpiter")


def to_ten(value: float) -> float:
    """Converte o tema de [-1, 1] para a nota de 0 a 10 (mesma proporção da barra do card)."""
    return round((value + 1) * 5, 1)


def _area(value: float) -> Dict[str, Any]:
    return {"score": to_ten(value), "label": daily_scoring.label(value)}


def _moon(sky: Dict[str, Any]) -> Dict[str, Any]:
    sign = sky.get("moon_sign")
    element = daily_scoring.ELEMENT_BY_SIGN.get(sign)
    return {
        "sign": sign,
        "phase": sky.get("moon_phase"),
        "element": element,
        "ruler": daily_scoring.SIGN_RULER.get(sign),
        "element_themes": [daily_scoring.THEME_NAMES[t] for t in daily_scoring.ELEMENT_THEMES.get(element, {})],
        "void_of_course": sky.get("void_of_course"),
    }


def dashboard_block(themes: Dict[str, float], sky: Dict[str, Any], positions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Parte pura: energia, Lua, áreas e planetas a partir dos temas e do céu do dia."""
    areas = {}
    for area, sources in AREA_THEMES.items():
        areas[area] = _area(sum(themes[t] for t in sources) / len(sources))
    return {
        "energy": _area(themes["energia"]),
        "moon": _moon(sky),
        "areas": areas,
        "planets": [{"planet": p["planet"], "sign": p["sign"], "degree": p["degree"],
                     "retrograde": p["retrograde"]} for p in positions],
    }


def collect_planets(target: date) -> List[Dict[str, Any]]:
    """Mercúrio, Vênus, Marte e Júpiter às 15h UTC (meio-dia de Brasília); falha devolve []."""
    from app.services import public_sky
    from app.services.fast_transits import NOON_UTC_HOUR
    try:
        positions = public_sky.planet_positions(datetime.combine(target, time(NOON_UTC_HOUR, 0)))
    except Exception as e:
        logger.warning("Posições dos planetas indisponíveis: %s", e)
        return []
    return [p for nome in DASHBOARD_PLANETS for p in positions if p["planet"] == nome]
