from datetime import datetime

import pytest

pytest.importorskip("swisseph")

from app.services import public_sky as ps  # noqa: E402

WHEN = datetime(2026, 10, 16, 13, 0)


def test_dez_corpos_com_signo_grau_e_longitude_valida():
    pos = ps.planet_positions(WHEN)
    assert [p["planet"] for p in pos][:3] == ["Sol", "Lua", "Mercúrio"] and len(pos) == 10
    assert all(0 <= p["longitude"] < 360 and 0 <= p["degree"] < 30 for p in pos)


def test_sol_em_libra_em_16_de_outubro():
    sun = ps.planet_positions(WHEN)[0]
    assert sun["sign"] == "Libra"


def test_aspectos_respeitam_orbe_e_ordem():
    fake = [{"planet": "A", "longitude": 10.0}, {"planet": "B", "longitude": 100.0},
            {"planet": "C", "longitude": 130.5}, {"planet": "D", "longitude": 200.0}]
    asp = ps.find_aspects(fake)
    kinds = {(x["a"], x["b"], x["aspect"]) for x in asp}
    assert ("A", "B", "quadratura") in kinds        # 90°
    assert ("A", "C", "trígono") in kinds           # 120,5° (orbe 0,5)
    assert ("A", "D", "oposição") not in kinds      # 190° está fora da orbe
    assert [x["orb"] for x in asp] == sorted(x["orb"] for x in asp)


def test_aspecto_atravessa_a_virada_360():
    fake = [{"planet": "A", "longitude": 358.0}, {"planet": "B", "longitude": 2.0}]
    assert ps.find_aspects(fake)[0]["aspect"] == "conjunção"


def test_sky_today_tem_tudo_para_a_pagina():
    s = ps.sky_today(WHEN)
    assert s["date"] == "2026-10-16" and s["universal_day"] == 9
    assert s["moon"]["sign"] and s["moon"]["phase"]
    assert isinstance(s["aspects"], list) and isinstance(s["mercury_retrograde"], bool)
