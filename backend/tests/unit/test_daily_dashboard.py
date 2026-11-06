from datetime import date

import pytest

from app.services import daily_dashboard as db
from app.services import daily_scoring
from app.services.astrology_calculator import ZODIAC_SIGNS

THEMES_OK = {"amor": 0.6, "trabalho": 0.2, "dinheiro": -0.4, "emocao": -0.1,
             "comunicacao": 0.0, "energia": 0.5}
SKY_OK = {"moon_sign": "Câncer", "moon_phase": "Lua Crescente",
          "void_of_course": {"active": True, "ends_at": "14:30"}, "mercury_retrograde": False}
PLANETS_OK = [{"planet": "Mercúrio", "sign": "Libra", "degree": 3, "longitude": 183.2, "retrograde": True},
              {"planet": "Vênus", "sign": "Escorpião", "degree": 12, "longitude": 222.0, "retrograde": False}]


def test_to_ten_leva_de_menos_um_a_zero_e_um_a_dez():
    assert db.to_ten(-1) == 0
    assert db.to_ten(0) == 5
    assert db.to_ten(1) == 10
    assert db.to_ten(0.5) == 7.5


def test_energia_e_areas_seguem_os_temas():
    out = db.dashboard_block(THEMES_OK, SKY_OK, PLANETS_OK)
    assert out["energy"] == {"score": db.to_ten(0.5), "label": daily_scoring.label(0.5)}
    assert out["areas"]["amor"] == {"score": db.to_ten(0.6), "label": daily_scoring.label(0.6)}
    media_carreira = (0.2 + -0.4) / 2
    assert out["areas"]["carreira"] == {"score": db.to_ten(media_carreira), "label": daily_scoring.label(media_carreira)}
    assert out["areas"]["saude"]["score"] == db.to_ten(0.5)
    assert out["areas"]["familia"]["score"] == db.to_ten(-0.1)
    assert set(out["areas"]) == {"amor", "carreira", "saude", "familia"}


def test_lua_traz_signo_fase_elemento_regente_e_temas_do_elemento():
    moon = db.dashboard_block(THEMES_OK, SKY_OK, PLANETS_OK)["moon"]
    assert moon == {"sign": "Câncer", "phase": "Lua Crescente", "element": "agua", "ruler": "Lua",
                    "element_themes": ["emoções", "amor"],
                    "void_of_course": {"active": True, "ends_at": "14:30"}}


def test_signo_invalido_nao_quebra_e_vira_nulo():
    sky = {**SKY_OK, "moon_sign": "N/A", "moon_phase": "N/A"}
    out = db.dashboard_block(THEMES_OK, sky, PLANETS_OK)
    assert out["moon"]["element"] is None
    assert out["moon"]["ruler"] is None
    assert out["moon"]["element_themes"] == []


def test_planetas_saem_com_signo_grau_e_retrogrado_sem_longitude():
    out = db.dashboard_block(THEMES_OK, SKY_OK, PLANETS_OK)
    assert out["planets"] == [
        {"planet": "Mercúrio", "sign": "Libra", "degree": 3, "retrograde": True},
        {"planet": "Vênus", "sign": "Escorpião", "degree": 12, "retrograde": False},
    ]


def test_bloco_fica_em_faixa_de_0_a_10_nos_extremos():
    extremos = {"amor": 1.0, "trabalho": -1.0, "dinheiro": -1.0, "emocao": 1.0, "comunicacao": -1.0, "energia": 1.0}
    out = db.dashboard_block(extremos, SKY_OK, PLANETS_OK)
    assert out["energy"]["score"] == 10
    assert out["areas"]["amor"]["score"] == 10
    assert out["areas"]["carreira"]["score"] == 0


def test_collect_planets_devolve_quatro_planetas_na_ordem(monkeypatch):
    pytest.importorskip("swisseph")
    from app.services import public_sky

    def fake_positions(when):
        return [{"planet": nome, "sign": "Libra", "degree": 1, "longitude": 181.0, "retrograde": False}
                for nome in ("Júpiter", "Mercúrio", "Lua", "Marte", "Vênus")]

    monkeypatch.setattr(public_sky, "planet_positions", fake_positions)
    planetas = db.collect_planets(date(2026, 10, 16))
    assert [p["planet"] for p in planetas] == ["Mercúrio", "Vênus", "Marte", "Júpiter"]
    assert all(p["sign"] in ZODIAC_SIGNS for p in planetas)


def test_collect_planets_com_efemeride_falhando_devolve_lista_vazia(monkeypatch):
    from app.services import public_sky

    def quebra(when):
        raise RuntimeError("efeméride indisponível")

    monkeypatch.setattr(public_sky, "planet_positions", quebra)
    assert db.collect_planets(date(2026, 10, 16)) == []
