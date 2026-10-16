from datetime import datetime

import pytest

pytest.importorskip("swisseph")
pytest.importorskip("kerykeion")

from app.services import chart_wheel as cw  # noqa: E402


def test_formato_das_coordenadas_como_no_mapa_impresso():
    assert cw._coord(-40.3497, "e", "w") == "40w20'59"
    assert cw._coord(-3.6861, "n", "s") == "3s41'10"
    assert cw._coord(10.0, "n", "s") == "10n00'00"


def test_hms_e_aspecto_aplicativo_separativo_com_longitudes_conhecidas():
    assert cw._hms(11.300278) == "11:18:01"
    assert cw._hms(24.0) == "00:00:00"
    when = datetime(2026, 10, 16, 12)
    from app.services import ephemeris
    lons = {"sun": ephemeris.longitude("sun", when), "mars": ephemeris.longitude("mars", when)}
    # um planeta rápido contra um ponto fixo: o sentido (A/S) é consistente com a variação do desvio
    fixed = {"moon": ephemeris.longitude("moon", when), "ascendant": (ephemeris.longitude("moon", when) + 90) % 360}
    res = cw.is_applying("moon", "ascendant", 90.0, when, fixed)
    assert res is not None  # a Lua anda ~0,5°/h, então muda o desvio em 1h
    assert cw.is_applying("moon", "ascendant", 90.0, None, fixed) is None  # sem horário UTC não dá para saber
    assert lons["sun"] != lons["mars"]


def test_dados_completos_para_o_mapa_de_referencia_do_astro_com():
    # Mapa de referência (screenshot do Astro.com): 08/09/2017 11:48, Sobral (CE) 3°41'10"S 40°20'59"O
    data = cw.calculate_wheel_data(datetime(2017, 9, 8), "11:48", -3.686111, -40.349722, "America/Fortaleza")
    meta = data["meta"]
    assert meta["utc_time"] == "14:48" and meta["sidereal_time"] == "11:18:01"
    assert meta["latitude"] == "3s41'10" and meta["longitude"] == "40w20'59"
    assert meta["sun_sign"] == "Virgem" and meta["ascendant_sign"] == "Sagitário"
    byname = {p["name"]: p for p in data["planets"]}
    assert byname["Sol"]["sign"] == "Virgem" and int(byname["Sol"]["degree"]) == 16
    assert byname["Lua"]["sign"] == "Áries" and int(byname["Lua"]["degree"]) == 15
    assert byname["Quíron"]["sign"] == "Peixes" and int(byname["Quíron"]["degree"]) == 27
    assert byname["Nodo Norte"]["sign"] == "Leão" and int(byname["Nodo Norte"]["degree"]) == 24
    assert byname["Netuno"]["retrograde"] is True and byname["Marte"]["retrograde"] is False
    assert abs(data["ascendant"] % 30 - 21.82) < 0.05      # AC 21 Sag 49'
    assert abs(data["midheaven"] % 30 - 18.58) < 0.05      # MC 18 Vir 35'
    assert len(data["planets"]) == 12
    kinds = {(a["planet1"], a["planet2"]) for a in data["aspects"]}
    assert any("ascendant" in k or "midheaven" in k for k in kinds)
    assert all("applying" in a for a in data["aspects"])
