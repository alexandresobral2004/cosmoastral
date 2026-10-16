from datetime import datetime

import pytest

pytest.importorskip("swisseph")

from app.services import moon_calendar as mc  # noqa: E402
from app.services.astrology_calculator import ZODIAC_SIGNS  # noqa: E402

START = datetime(2026, 10, 16, 15, 0)


def test_fases_em_ordem_com_intervalo_de_uma_semana_e_ciclo_completo():
    ph = mc.next_phases(START, 60)
    assert [p["at"] for p in ph] == sorted(p["at"] for p in ph)
    names = [p["phase"] for p in ph]
    # a sequência sempre segue Nova -> Crescente -> Cheia -> Minguante
    order = ["Lua Nova", "Quarto Crescente", "Lua Cheia", "Quarto Minguante"]
    first = order.index(names[0])
    assert names == [order[(first + i) % 4] for i in range(len(names))]
    assert len(ph) >= 7  # ~8 fases em 60 dias
    assert all(p["moon_sign"] in ZODIAC_SIGNS for p in ph)


def test_lua_nova_de_outubro_de_2026_cai_em_libra_ou_escorpiao_perto_de_dia_10():
    ph = mc.next_phases(datetime(2026, 10, 1), 20)
    nova = next(p for p in ph if p["phase"] == "Lua Nova")
    assert nova["at"].startswith("2026-10-1")
    assert nova["moon_sign"] == "Libra"


def test_passagens_seguem_o_zodiaco_e_duram_cerca_de_dois_dias_e_meio():
    ps = mc.sign_passages(START, 30)
    signs = [p["sign"] for p in ps]
    for a, b in zip(signs, signs[1:]):
        assert ZODIAC_SIGNS.index(b) == (ZODIAC_SIGNS.index(a) + 1) % 12
    inner = [p for p in ps if p["enter"] and p["leave"]]
    assert inner
    for p in inner:
        hours = (datetime.fromisoformat(p["leave"]) - datetime.fromisoformat(p["enter"])).total_seconds() / 3600
        assert 40 <= hours <= 75
    assert ps[0]["enter"] is None and ps[-1]["leave"] is None


def test_calendario_completo():
    c = mc.moon_calendar(START, 30)
    assert c["current_sign"] in ZODIAC_SIGNS and c["phases"] and c["passages"]
    assert c["passages"][0]["sign"] == c["current_sign"]
