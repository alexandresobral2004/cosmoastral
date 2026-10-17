"""Constantes do horóscopo do blog: signos, períodos, casas e as cinco áreas da vida em foco."""
from typing import Dict, List

# slug da URL -> nome (a ordem é a do zodíaco; o índice é o número do signo)
SIGNS: List[Dict[str, str]] = [
    {"slug": "aries", "name": "Áries"}, {"slug": "touro", "name": "Touro"}, {"slug": "gemeos", "name": "Gêmeos"},
    {"slug": "cancer", "name": "Câncer"}, {"slug": "leao", "name": "Leão"}, {"slug": "virgem", "name": "Virgem"},
    {"slug": "libra", "name": "Libra"}, {"slug": "escorpiao", "name": "Escorpião"},
    {"slug": "sagitario", "name": "Sagitário"}, {"slug": "capricornio", "name": "Capricórnio"},
    {"slug": "aquario", "name": "Aquário"}, {"slug": "peixes", "name": "Peixes"},
]
SIGN_NAMES = [s["name"] for s in SIGNS]
SIGN_BY_SLUG = {s["slug"]: s["name"] for s in SIGNS}

PERIODS = ("DIARIO", "SEMANAL", "MENSAL")
PERIOD_SLUGS = {"diario": "DIARIO", "semanal": "SEMANAL", "mensal": "MENSAL"}

# Áreas pedidas: vida amorosa, trabalho, lado emocional, inclinações para o futuro e família.
AREAS = ["amor", "trabalho", "emocional", "futuro", "familia"]
AREA_TITLES = {"amor": "Vida amorosa", "trabalho": "Trabalho", "emocional": "Lado emocional",
               "futuro": "Inclinações para o futuro", "familia": "Família"}

# Horóscopo solar: cada signo vê o zodíaco a partir de si (casa 1 = o próprio signo, método dos signos inteiros).
HOUSE_THEMES = {
    1: "você e a sua forma de se apresentar", 2: "dinheiro, recursos e autovalorização",
    3: "conversas, estudos e deslocamentos curtos", 4: "casa, família e raízes",
    5: "romance, prazer e criatividade", 6: "rotina de trabalho e cuidado do dia a dia",
    7: "parcerias e relacionamentos a dois", 8: "intimidade e vínculos profundos",
    9: "estudos, viagens e visão de futuro", 10: "carreira e reconhecimento",
    11: "amizades, grupos e projetos de futuro", 12: "recolhimento e vida interior",
}
# Casas que sustentam cada área; o redator recebe isso para ancorar o texto no que foi calculado.
AREA_HOUSES = {"amor": [5, 7], "trabalho": [2, 6, 10], "emocional": [1, 8, 12], "futuro": [9, 11], "familia": [4, 3]}
AREA_PLANETS = {"amor": ["Vênus", "Marte"], "trabalho": ["Saturno", "Marte", "Mercúrio", "Sol"],
                "emocional": ["Lua", "Netuno"], "futuro": ["Júpiter", "Urano", "Saturno"], "familia": ["Lua", "Vênus"]}

# Mínimo e máximo de palavras por área, por período (o validador reprova fora dessa janela).
WORDS = {"DIARIO": (25, 75), "SEMANAL": (40, 110), "MENSAL": (50, 140)}
# O que o prompt pede: um pouco acima do mínimo, porque a IA costuma ficar abaixo do que lhe pedem.
ASK_WORDS = {"DIARIO": (35, 70), "SEMANAL": (55, 100), "MENSAL": (70, 130)}
