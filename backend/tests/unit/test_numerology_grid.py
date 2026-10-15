"""Nome e data fictícios; valores conferidos à mão e pelas regras do mapa de referência."""
from datetime import datetime

from app.services.numerology_grid import (
    build_grid,
    challenges,
    letter_transit,
    pinnacles,
    reduction_chain,
)

NAME = "Ana Maria Lima"
BIRTH = datetime(1990, 3, 5)


def test_reduction_chain_does_not_stop_at_master_numbers():
    assert reduction_chain(49) == [49, 13, 4]
    assert reduction_chain(29) == [29, 11, 2]


def test_cadeias_de_alma_personalidade_e_caminho_de_vida():
    grid = build_grid(NAME, BIRTH, 2026)
    assert grid["soul"] == [23, 5]  # vogais: 2 + 11 + 10; nomes reduzidos 2+2+1
    assert grid["personality"] == [25, 16, 7]  # consoantes: 5 + 13 + 7; nomes reduzidos 5+4+7
    assert grid["life_path"] == [27, 9]  # 5 + 3 + (1+9+9+0)
    assert grid["karmic_numbers"] == [16]
    assert grid["karmic_lessons"] == [2, 6, 7, 8]


def test_tabela_de_ocorrencia_do_nome():
    occurrences = build_grid(NAME, BIRTH, 2026)["digit_occurrences"]
    assert [occurrences[d] for d in range(1, 10)] == [5, 0, 1, 2, 1, 0, 0, 0, 3]
    assert sum(occurrences.values()) == 12


def test_pinaculos_e_desafios():
    peaks = pinnacles(BIRTH)
    assert [p["number"] for p in peaks] == [8, 6, 5, 4]
    assert [p["end_age"] for p in peaks] == [27, 36, 45, 54]
    assert [p["end_year"] for p in peaks] == [2017, 2026, 2035, 2044]
    assert challenges(BIRTH) == [2, 4, 2, 2]


def test_progressao():
    rows = build_grid(NAME, BIRTH, 2026, years=3)["progression"]
    assert [r["physical_age"] for r in rows] == [36, 37, 38]
    assert [r["personal_year"] for r in rows] == [9, 1, 2]
    assert [r["letter_transit"]["letter"] for r in rows] == ["I", "I", "I"]


def test_transito_de_letra_comeca_na_primeira_letra():
    assert letter_transit(NAME, 0) == {"letter": "A", "number": 1}
    assert letter_transit(NAME, 1) == {"letter": "N", "number": 5}
