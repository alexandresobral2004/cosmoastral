from datetime import date

import pytest

pytest.importorskip("swisseph")

from app.services import daily_scoring as ds  # noqa: E402
from app.services import fast_transits as ft  # noqa: E402


def test_aspecto_encontrado_com_o_orbe_certo():
    out = ft.aspects_to_natal({"Sol": 100.0}, {"sun": 100.5})
    assert out == [{"planet": "Sol", "aspect_type": "conjunção", "natal_point": "Sol", "orb": 0.5, "max_orb": 4.0}]
    quad = ft.aspects_to_natal({"Sol": 100.0}, {"moon": 10.0})
    assert quad[0]["aspect_type"] == "quadratura" and quad[0]["orb"] == 0.0 and quad[0]["natal_point"] == "Lua"


def test_ordena_pelo_orbe_relativo_ao_maximo():
    # Sol a 2° (2/4 = 0,5) vem depois da Lua a 1° (1/3 = 0,33)
    out = ft.aspects_to_natal({"Sol": 100.0, "Lua": 200.0}, {"sun": 102.0, "venus": 201.0})
    assert [(a["planet"], a["orb"]) for a in out] == [("Lua", 1.0), ("Sol", 2.0)]


def test_orbe_curto_dos_rapidos_deixa_fora_aspecto_largo():
    assert ft.aspects_to_natal({"Lua": 100.0}, {"sun": 104.0}) == []          # 4° > 3°
    assert ft.aspects_to_natal({"Lua": 100.0}, {"sun": 102.5})[0]["orb"] == 2.5
    assert ft.aspects_to_natal({"Sol": 100.0}, {"sun": 103.9})                  # 3,9° <= 4°


def test_aspecto_atravessa_a_virada_360_e_respeita_o_limite():
    out = ft.aspects_to_natal({"Marte": 359.0}, {"venus": 1.0})
    assert out[0]["aspect_type"] == "conjunção" and out[0]["orb"] == 2.0
    many = {k: float(i * 7) for i, k in enumerate(ft.TRANSIT_BODIES)}
    natal = {k: float(i * 11) for i, k in enumerate(ft.NATAL_POINTS.values())}
    assert len(ft.aspects_to_natal(many, natal, limit=3)) <= 3


def test_ponto_natal_ausente_e_ignorado():
    assert ft.aspects_to_natal({"Sol": 10.0}, {}) == []


def test_longitudes_de_transito_validas():
    lons = ft.transit_longitudes(date(2026, 10, 16))
    assert set(lons) == set(ft.TRANSIT_BODIES) and all(0 <= v < 360 for v in lons.values())


def test_pontuacao_usa_orbe_maximo_do_transito_rapido():
    exato = ds.transit_effect({"planet": "Vênus", "aspect_type": "trígono", "natal_point": "Sol",
                               "orb": 0.0, "max_orb": 3.0})
    largo = ds.transit_effect({"planet": "Vênus", "aspect_type": "trígono", "natal_point": "Sol",
                               "orb": 2.9, "max_orb": 3.0})
    assert exato["value"] > largo["value"] > 0
    lua = ds.transit_effect({"planet": "Lua", "aspect_type": "conjunção", "natal_point": "Lua",
                             "orb": 0.0, "max_orb": 3.0})
    assert lua["value"] > 0
