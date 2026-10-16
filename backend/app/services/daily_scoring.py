"""
Motor de pontuação da orientação diária (determinístico, sem IA).

Entrada: ciclos numerológicos do dia, céu do dia (Lua) e trânsitos ativos sobre o mapa natal.
Saída: vetor de temas de -1 a +1, convergências e tensões entre céu e números.
Pesos e tabelas ficam aqui, em dados, para serem revisados sem mexer na lógica.
"""
from typing import Any, Dict, List, Optional

THEMES = ("amor", "trabalho", "dinheiro", "emocao", "comunicacao", "energia")

ASTRO_WEIGHT = 0.6
NUMERO_WEIGHT = 0.4
MONTH_FACTOR = 0.3
YEAR_FACTOR = 0.2

# Número -> planeta-ponte (editável; escolas divergem em 4, 7 e 9).
BRIDGE_PLANET = {1: "Sol", 2: "Lua", 3: "Júpiter", 4: "Saturno", 5: "Mercúrio",
                 6: "Vênus", 7: "Netuno", 8: "Saturno", 9: "Marte"}
MASTER_BASE = {11: 2, 22: 4, 33: 6}

# Tom de cada número em pesos por tema (síntese própria).
NUMBER_THEMES: Dict[int, Dict[str, float]] = {
    1: {"energia": 0.6, "trabalho": 0.4},
    2: {"amor": 0.5, "emocao": 0.3, "comunicacao": 0.3},
    3: {"comunicacao": 0.7, "amor": 0.3, "energia": 0.2},
    4: {"trabalho": 0.6, "dinheiro": 0.4},
    5: {"comunicacao": 0.4, "energia": 0.4, "dinheiro": 0.2},
    6: {"amor": 0.6, "emocao": 0.3},
    7: {"emocao": 0.4, "energia": -0.3},
    8: {"dinheiro": 0.6, "trabalho": 0.5},
    9: {"emocao": 0.4, "amor": 0.2, "energia": -0.1},
}

# Valor de cada aspecto (positivo flui, negativo pede esforço). Conjunção depende do planeta.
ASPECT_VALUE = {"trígono": 1.0, "sextil": 0.7, "quadratura": -0.7, "oposição": -0.8, "conjunção": 0.0}
PLANET_WEIGHT = {"Júpiter": 0.6, "Saturno": 0.6, "Urano": 0.5, "Netuno": 0.4, "Plutão": 0.5,
                 "Marte": 0.5, "Vênus": 0.5, "Mercúrio": 0.4, "Sol": 0.5, "Lua": 0.3}
CONJUNCTION_VALUE = {"Lua": 0.2, "Júpiter": 0.7, "Vênus": 0.6, "Sol": 0.3, "Mercúrio": 0.2,
                     "Marte": -0.3, "Saturno": -0.4, "Urano": -0.3, "Netuno": -0.2, "Plutão": -0.3}
# Tema afetado pelo ponto natal tocado.
NATAL_THEME = {"Sol": "energia", "Lua": "emocao", "Mercúrio": "comunicacao", "Vênus": "amor",
               "Marte": "energia", "Júpiter": "trabalho", "Saturno": "trabalho", "Ascendente": "energia"}
# Planeta em trânsito também empurra um segundo tema.
PLANET_THEME = {"Júpiter": "dinheiro", "Saturno": "trabalho", "Urano": "comunicacao",
                "Netuno": "emocao", "Plutão": "energia"}

ELEMENT_BY_SIGN = {
    "Áries": "fogo", "Leão": "fogo", "Sagitário": "fogo",
    "Touro": "terra", "Virgem": "terra", "Capricórnio": "terra",
    "Gêmeos": "ar", "Libra": "ar", "Aquário": "ar",
    "Câncer": "agua", "Escorpião": "agua", "Peixes": "agua",
}
ELEMENT_THEMES = {"fogo": {"energia": 0.3}, "terra": {"trabalho": 0.2, "dinheiro": 0.3},
                  "ar": {"comunicacao": 0.3}, "agua": {"emocao": 0.3, "amor": 0.2}}
SIGN_RULER = {"Áries": "Marte", "Touro": "Vênus", "Gêmeos": "Mercúrio", "Câncer": "Lua", "Leão": "Sol",
              "Virgem": "Mercúrio", "Libra": "Vênus", "Escorpião": "Marte", "Sagitário": "Júpiter",
              "Capricórnio": "Saturno", "Aquário": "Saturno", "Peixes": "Júpiter"}

LABELS = ((0.5, "Muito favorável"), (0.2, "Favorável"), (-0.2, "Neutro"), (-0.5, "Cautela"))
THEME_NAMES = {"amor": "amor", "trabalho": "trabalho", "dinheiro": "dinheiro",
               "emocao": "emoções", "comunicacao": "comunicação", "energia": "energia"}


def _clamp(x: float) -> float:
    return max(-1.0, min(1.0, x))


def label(value: float) -> str:
    for limit, text in LABELS:
        if value >= limit:
            return text
    return "Atenção"


def _base(number: int) -> int:
    return MASTER_BASE.get(number, number)


def number_vector(cycles: Dict[str, Any]) -> Dict[str, float]:
    """Vetor numerológico: dia + 0,3·mês + 0,2·ano."""
    vec = {t: 0.0 for t in THEMES}
    for key, factor in (("day", 1.0), ("month", MONTH_FACTOR), ("year", YEAR_FACTOR)):
        number = _base(cycles[key]["number"])
        for theme, w in NUMBER_THEMES.get(number, {}).items():
            vec[theme] += w * factor
    return {t: _clamp(v) for t, v in vec.items()}


def transit_effect(transit: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Efeito de um trânsito: tema, valor assinado e força (queda linear pelo orbe)."""
    planet, aspect = transit.get("planet"), transit.get("aspect_type")
    natal = transit.get("natal_point")
    if aspect not in ASPECT_VALUE:
        return None
    value = CONJUNCTION_VALUE.get(planet, 0.0) if aspect == "conjunção" else ASPECT_VALUE[aspect]
    if planet == "Júpiter" and value < 0:
        value *= 0.5  # Júpiter amplia, mesmo na tensão
    orb = transit.get("orb")
    scale = float(transit.get("max_orb") or 8.0)  # trânsitos rápidos têm orbe máximo menor
    falloff = 1.0 if orb is None else max(0.0, 1 - abs(float(orb)) / scale)
    strength = PLANET_WEIGHT.get(planet, 0.4) * falloff
    return {"planet": planet, "aspect": aspect, "natal": natal, "orb": orb,
            "theme": NATAL_THEME.get(natal, "energia"),
            "second_theme": PLANET_THEME.get(planet),
            "value": _clamp(value * strength)}


def sky_vector(sky: Dict[str, Any], transits: List[Dict[str, Any]]):
    vec = {t: 0.0 for t in THEMES}
    effects = []
    for tr in transits:
        eff = transit_effect(tr)
        if not eff or eff["value"] == 0:
            continue
        effects.append(eff)
        vec[eff["theme"]] += eff["value"]
        if eff["second_theme"]:
            vec[eff["second_theme"]] += eff["value"] * 0.5
    element = ELEMENT_BY_SIGN.get(sky.get("moon_sign"))
    for theme, w in ELEMENT_THEMES.get(element, {}).items():
        vec[theme] += w
    if (sky.get("void_of_course") or {}).get("active"):
        vec["trabalho"] -= 0.3
        vec["dinheiro"] -= 0.4
    if sky.get("mercury_retrograde"):
        vec["comunicacao"] -= 0.3
    return {t: _clamp(v) for t, v in vec.items()}, effects


def find_convergences(cycles, sky, effects, sky_vec, num_vec):
    """Convergência: o planeta-ponte do dia pessoal está ativo no céu; tensão: número e céu discordam."""
    bridge = BRIDGE_PLANET.get(_base(cycles["day"]["number"]))
    convergences, tensions = [], []
    for eff in effects:
        if eff["planet"] == bridge and eff["value"] > 0:
            convergences.append({"theme": eff["theme"],
                                 "why": f"dia pessoal {cycles['day']['number']} (planeta {bridge}) "
                                        f"com {bridge} em {eff['aspect']} ao seu {eff['natal']}"})
    ruler = SIGN_RULER.get(sky.get("moon_sign"))
    if ruler and ruler == bridge:
        top = max(num_vec, key=num_vec.get)
        convergences.append({"theme": top,
                             "why": f"dia pessoal {cycles['day']['number']} e Lua em "
                                    f"{sky['moon_sign']} (regida por {ruler}) vão na mesma direção"})
    for theme in THEMES:
        if num_vec[theme] >= 0.3 and sky_vec[theme] <= -0.3:
            tensions.append({"theme": theme,
                             "why": f"o dia pessoal convida a agir em {THEME_NAMES[theme]}, "
                                    f"mas o céu pede cautela"})
    return convergences, tensions


def score_day(cycles: Dict[str, Any], sky: Dict[str, Any], transits: List[Dict[str, Any]]) -> Dict[str, Any]:
    num_vec = number_vector(cycles)
    sky_vec, effects = sky_vector(sky, transits)
    themes = {t: round(_clamp(ASTRO_WEIGHT * sky_vec[t] + NUMERO_WEIGHT * num_vec[t]), 2) for t in THEMES}
    convergences, tensions = find_convergences(cycles, sky, effects, sky_vec, num_vec)
    for c in convergences:  # bônus de convergência
        themes[c["theme"]] = round(_clamp(themes[c["theme"]] + 0.1), 2)
    return {
        "themes": themes,
        "labels": {t: label(v) for t, v in themes.items()},
        "convergences": convergences,
        "tensions": tensions,
        "transits": [{k: e[k] for k in ("planet", "aspect", "natal", "orb", "theme")} for e in effects],
    }
