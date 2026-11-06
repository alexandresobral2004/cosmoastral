import json
from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest

from app.services import daily_guidance_service as gs

CHART = SimpleNamespace(latitude=-23.55, longitude=-46.63, birth_date=datetime(1990, 8, 15))

SKY = {"moon_sign": "Leão", "void_of_course": {"active": False, "ends_at": None}, "mercury_retrograde": False}
RAW = [
    {"planet": "Júpiter", "aspect_type": "trígono", "natal_point": "Sol",
     "start_date": "2026-10-01T00:00:00", "end_date": "2026-10-21T00:00:00"},
    {"planet": "Saturno", "aspect_type": "quadratura", "natal_point": "Lua",
     "start_date": "2026-11-01T00:00:00", "end_date": "2026-11-20T00:00:00"},  # fora do dia
    {"planet": "Urano", "aspect_type": "quincúncio", "natal_point": "Sol",
     "start_date": "2026-10-01T00:00:00", "end_date": "2026-10-30T00:00:00"},  # aspecto não usado
]
D = date(2026, 10, 16)


def test_filtra_so_transitos_ativos_e_validos():
    out = gs.active_transits(RAW, D)
    assert [t["planet"] for t in out] == ["Júpiter"]


def test_orbe_estimado_zero_no_centro_e_maximo_nas_pontas():
    t = RAW[0]
    assert gs.estimate_orb(t, date(2026, 10, 11)) == 0
    assert gs.estimate_orb(t, date(2026, 10, 1)) == gs.ORB_MAX
    assert gs.estimate_orb({"start_date": None, "end_date": None}, D) is None


def test_payload_completo_e_hash_estavel():
    p = gs.assemble_payload(datetime(1990, 8, 15), D, SKY, gs.active_transits(RAW, D))
    assert p["personal"]["day"] == 5 and p["date"] == "2026-10-16"
    assert set(p) >= {"themes", "labels", "convergences", "tensions", "sky", "personal", "transits"}
    again = gs.assemble_payload(datetime(1990, 8, 15), D, SKY, gs.active_transits(RAW, D))
    assert gs.input_hash(p) == gs.input_hash(again)
    other = gs.assemble_payload(datetime(1990, 8, 15), date(2026, 10, 17), SKY, [])
    assert gs.input_hash(p) != gs.input_hash(other)


def test_write_text_cai_no_modelo_sem_ia():
    p = gs.assemble_payload(datetime(1990, 8, 15), D, SKY, [])
    assert gs.write_text(p, None)["gerado_por"] == "modelo"
    good = json.dumps({"clima": "Dia leve.", "acoes": [{"tipo": "fazer", "texto": "Caminhe."}]})
    assert gs.write_text(p, lambda **k: good)["gerado_por"] == "ia"
    assert gs.write_text(p, lambda **k: "lixo")["gerado_por"] == "modelo"


def test_collect_sky_pede_o_ceu_do_dia_alvo_ao_meio_dia(monkeypatch):
    pytest.importorskip("swisseph")
    from app.services import daily_info_calculator

    pedidos = []

    def fake_info(**kwargs):
        pedidos.append(kwargs)
        return {"moon_sign": "Áries", "moon_phase": "Lua Nova"}

    monkeypatch.setattr(daily_info_calculator, "get_daily_info", fake_info)
    gs.collect_sky(CHART, date(2026, 10, 16))
    assert pedidos[0]["target_date"] == datetime(2026, 10, 16, 12, 0)


def test_lua_muda_de_signo_em_dias_diferentes():
    pytest.importorskip("swisseph")
    d = date(2026, 10, 16)
    assert gs.collect_sky(CHART, d)["moon_sign"] != gs.collect_sky(CHART, d + timedelta(days=3))["moon_sign"]


def test_mercurio_retrogrado_segue_o_instante_das_15h_utc():
    # 2027-10-07: Mercúrio anda para trás às 15h UTC (meio-dia de Brasília), mas não às 12h UTC
    pytest.importorskip("swisseph")
    assert gs.collect_sky(CHART, date(2027, 10, 7))["mercury_retrograde"] is True


def test_semana_tem_mais_de_um_signo_da_lua(monkeypatch):
    pytest.importorskip("swisseph")
    monkeypatch.setattr(gs, "collect_raw_transits", lambda chart, months_ahead=1: [])
    monkeypatch.setattr(gs, "collect_fast_transits", lambda chart, day: [])
    dias = gs.week_overview(CHART, date(2026, 10, 16), days=7)
    assert len({d["moon_sign"] for d in dias}) >= 2
