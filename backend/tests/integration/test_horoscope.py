"""Horóscopo do blog: janelas, casas por signo solar, travas do redator, rotina idempotente e API pública."""
import json
from datetime import date

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import Horoscope, User  # noqa: E402
from app.services.horoscope import pipeline, sky, writer  # noqa: E402
from app.services.horoscope.constants import AREAS, SIGNS  # noqa: E402

BOSS = "chefe.horoscopo@example.com"
DAY = date(2026, 10, 17)  # sábado


# ---------------------------------------------------------------- céu calculado

def test_janelas_dos_tres_periodos():
    d = sky.window("DIARIO", DAY)
    s = sky.window("SEMANAL", DAY)
    m = sky.window("MENSAL", DAY)
    assert d["key"] == "2026-10-17"
    assert (s["start"], s["end"], s["key"]) == (date(2026, 10, 12), date(2026, 10, 18), "2026-W42")
    assert (m["start"], m["end"], m["key"]) == (date(2026, 10, 1), date(2026, 10, 31), "2026-10")
    assert sky.window("MENSAL", date(2026, 12, 5))["end"] == date(2026, 12, 31)


def test_casa_pelo_signo_solar():
    assert sky.house("Libra", "Libra") == 1
    assert sky.house("Áries", "Libra") == 7  # oposto = casa 7 (parcerias)
    assert sky.house("Virgem", "Libra") == 12
    assert sky.house("Áries", "Áries") == 1 and sky.house("Peixes", "Áries") == 12


def test_ceu_do_dia_tem_posicoes_e_lua():
    shared = sky.sky("DIARIO", DAY)
    assert {p["planeta"] for p in shared["posicoes"]} >= {"Sol", "Lua", "Vênus", "Saturno"}
    assert shared["lua"]["signos_do_dia"]
    facts = sky.for_sign(shared, "Libra")
    sol = next(p for p in facts["posicoes"] if p["planeta"] == "Sol")
    assert sol["signo"] == "Libra" and sol["casa"] == 1 and set(facts["foco_por_area"]) == set(AREAS)


def test_mensal_traz_as_quatro_fases_da_lua():
    fases = [f["fase"] for f in sky.sky("MENSAL", DAY)["lua"]["fases"]]
    assert "Lua Nova" in fases and "Lua Cheia" in fases


# ---------------------------------------------------------------- travas do redator

def _facts():
    return sky.for_sign(sky.sky("DIARIO", DAY), "Libra")


ABERTURAS = {"amor": "Vênus na sua casa do romance", "trabalho": "Mercúrio pede foco nas tarefas",
             "emocional": "Você pode acordar mais sensível", "futuro": "Júpiter amplia a sua visão",
             "familia": "Em casa, a Lua pede acolhimento"}


def _good(words=40):
    texto = " ".join(["palavra"] * words)
    return {"resumo": "Um dia de conversas leves.", "dica": "Respire antes de responder.",
            "areas": {a: f"{ABERTURAS[a]}. {texto}" for a in AREAS}}


def test_areas_com_a_mesma_abertura_sao_reprovadas():
    data = _good()
    for a in ("amor", "trabalho", "emocional"):
        data["areas"][a] = "Com Vênus na casa " + data["areas"][a]
    assert writer.check(data, "DIARIO", _facts())["reason"].startswith("três ou mais áreas")


def test_texto_modelo_so_cita_astro_que_esta_nas_casas_da_area():
    out = writer.fallback_text(_facts(), "DIARIO")
    assert "Nenhum dos astros" in out["areas"]["amor"] or "Vênus" in out["areas"]["amor"]
    assert "dinheiro, recursos e autovalorização, e isso toca no seu jeito de dar e receber carinho" not in out["areas"]["amor"]


def test_texto_valido_passa():
    assert writer.validate(_good(), "DIARIO", _facts())["areas"]["amor"].startswith("Vênus")


@pytest.mark.parametrize("mut,motivo", [
    (lambda d: d["areas"].pop("familia"), "área faltando"),
    (lambda d: d["areas"].update(amor="curto demais"), "curto"),
    (lambda d: d["areas"].update(amor="palavra " * 200), "longo"),
    (lambda d: d["areas"].update(trabalho=d["areas"]["trabalho"] + " Cuidado com um acidente."), "fatalismo"),
    (lambda d: d["areas"].update(trabalho=d["areas"]["trabalho"] + " Faça um investimento financeiro."), "dinheiro"),
    (lambda d: d["areas"].update(emocional=d["areas"]["emocional"] + " É fundamental respirar."), "clichê"),
    (lambda d: d.update(resumo=""), "sem resumo"),
])
def test_travas_reprovam(mut, motivo):
    data = _good()
    mut(data)
    assert writer.validate(data, "DIARIO", _facts()) is None, motivo


def test_investir_tempo_no_relacionamento_nao_e_conselho_financeiro():
    data = _good()
    data["areas"]["amor"] += " Vale investir tempo em quem você ama."
    assert writer.validate(data, "DIARIO", _facts())


def test_reprovacao_volta_para_a_ia_como_correcao():
    facts, prompts = _facts(), []
    ruim = _good()
    ruim["areas"]["amor"] += " É essencial conversar."

    def generate(**kw):
        prompts.append(kw["user_prompt"])
        return json.dumps(ruim if len(prompts) == 1 else _good())

    assert writer.ai_text(facts, "DIARIO", generate)
    assert "foi recusada" in prompts[1] and "é essencial" in prompts[1].lower()


def test_astro_fora_do_ceu_calculado_e_reprovado():
    facts = _facts()
    facts["posicoes"] = [p for p in facts["posicoes"] if p["planeta"] != "Netuno"]
    facts["aspectos"] = [a for a in facts["aspectos"] if "Netuno" not in (a["a"], a["b"])]
    data = _good()
    data["areas"]["futuro"] += " Netuno traz visões."
    assert writer.validate(data, "DIARIO", facts) is None


def test_signo_alheio_ao_ceu_e_reprovado():
    facts = {"signo_solar": "Libra", "posicoes": [{"planeta": "Sol", "signo": "Libra"}], "periodo": "DIARIO"}
    data = _good()
    data["areas"]["amor"] += " Com Escorpião à vista."
    assert writer.validate(data, "DIARIO", facts) is None


def test_ia_tenta_de_novo_e_o_jev_pode_reprovar():
    facts = _facts()
    calls = []

    def generate(**kw):
        calls.append(kw)
        return "sem json" if len(calls) == 1 else json.dumps(_good())

    out = writer.ai_text(facts, "DIARIO", generate, verify=lambda t, d: True)
    assert out and out["gerado_por"] == "ia" and out["verificado_por_jev"] is True and len(calls) == 2
    assert writer.ai_text(facts, "DIARIO", lambda **kw: json.dumps(_good()), verify=lambda t, d: False) is None


def test_texto_modelo_cobre_as_cinco_areas_e_passa_nas_travas_de_conteudo():
    facts = _facts()
    out = writer.fallback_text(facts, "DIARIO")
    assert set(out["areas"]) == set(AREAS) and out["gerado_por"] == "modelo"
    whole = " ".join(out["areas"].values()) + out["resumo"]
    assert not writer.FATALIST.search(whole) and not writer.MEDICAL_LEGAL_MONEY.search(whole) and not writer.CLICHES.search(whole)


# ---------------------------------------------------------------- rotina e API

@pytest.fixture()
def ctx(monkeypatch):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.query(Horoscope).delete()
    db.query(User).filter(User.email == BOSS).delete()
    db.commit()
    monkeypatch.setattr(settings, "ADMIN_EMAILS", BOSS)
    monkeypatch.setattr(settings, "TYPESAFE_API_KEY", "")  # sem Jev de verdade nos testes
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app), db
    app.dependency_overrides.pop(get_db, None)
    db.close()


def test_rotina_cria_12_signos_por_periodo_e_nao_repete(ctx):
    client, db = ctx
    out = pipeline.run_all(db, DAY)  # sem IA: texto-modelo
    assert [r["created"] for r in out] == [12, 12, 12]
    assert db.query(Horoscope).count() == 36
    again = pipeline.run_all(db, DAY)
    assert all(r["created"] == 0 for r in again) and db.query(Horoscope).count() == 36


def test_rotina_completa_so_o_que_falta(ctx):
    client, db = ctx
    pipeline.ensure_period(db, "DIARIO", DAY)
    db.query(Horoscope).filter_by(sign="peixes").delete()
    db.commit()
    assert pipeline.ensure_period(db, "DIARIO", DAY)["created"] == 1


APROVA = lambda texto, dados: True  # noqa: E731  (o Jev aprova)


def test_rotina_usa_a_ia_quando_ela_passa_nas_travas_e_no_jev(ctx):
    client, db = ctx
    r = pipeline.ensure_period(db, "DIARIO", DAY, generate=lambda **kw: json.dumps(_good()), verify=APROVA)
    assert r["fallbacks"] == 0 and r["rascunhos"] == 0
    assert {(h.generated_by, h.status, h.jev_checked) for h in db.query(Horoscope).all()} == {("ia", "PUBLICADO", True)}


def test_sem_o_aval_do_jev_nada_vai_ao_ar(ctx):
    """Sem verificador (sem chave) ou com o Jev fora do ar (None): tudo fica como rascunho."""
    client, db = ctx
    pipeline.ensure_period(db, "DIARIO", DAY, generate=lambda **kw: json.dumps(_good()))
    pipeline.ensure_period(db, "SEMANAL", DAY, generate=lambda **kw: json.dumps(_good()), verify=lambda t, d: None)
    assert {h.status for h in db.query(Horoscope).all()} == {"RASCUNHO"}
    assert client.get("/api/public/horoscope/diario").json()["signs"] == []
    assert client.get("/api/public/horoscope/diario/libra").status_code == 404


def test_jev_reprova_a_ia_e_o_texto_modelo_tambem_passa_por_ele(ctx):
    client, db = ctx
    vistos = []

    def jev(texto, dados):
        vistos.append(texto)
        return False  # reprova tudo

    r = pipeline.ensure_period(db, "DIARIO", DAY, generate=lambda **kw: json.dumps(_good()), verify=jev)
    assert r["fallbacks"] == 12 and r["rascunhos"] == 12
    assert {(h.generated_by, h.status) for h in db.query(Horoscope).all()} == {("modelo", "RASCUNHO")}
    assert len(vistos) == 12 * 3 + 12  # 3 tentativas da IA por signo + o texto-modelo de cada um


def test_texto_modelo_aprovado_pelo_jev_vai_ao_ar(ctx):
    client, db = ctx
    pipeline.ensure_period(db, "DIARIO", DAY, verify=APROVA)  # sem IA
    assert {(h.generated_by, h.status) for h in db.query(Horoscope).all()} == {("modelo", "PUBLICADO")}


def test_api_publica_lista_e_detalha(ctx):
    client, db = ctx
    pipeline.ensure_period(db, "DIARIO", DAY, verify=APROVA)
    lista = client.get("/api/public/horoscope/diario").json()
    assert lista["label"] == "17/10/2026" and len(lista["signs"]) == 12
    um = client.get("/api/public/horoscope/diario/libra").json()
    assert um["name"] == "Libra" and [a["id"] for a in um["areas"]] == AREAS
    assert client.get("/api/public/horoscope/semanal/libra").status_code == 404  # ainda sem edição
    assert client.get("/api/public/horoscope/anual").status_code == 404
    assert client.get("/api/public/horoscope/diario/dragao").status_code == 404


def test_admin_aprova_rascunho_e_despublica(ctx, monkeypatch):
    client, db = ctx
    # nunca chamar a IA de verdade nos testes (o container local tem chave da OpenAI)
    monkeypatch.setattr("app.services.ai_provider_service.get_ai_provider", lambda: None)
    assert client.post("/api/admin/horoscope/run").status_code in (401, 403)
    db.add(User(email=BOSS, name="Chefe", is_active=True, email_verified=True))
    db.commit()
    h = {"Authorization": f"Bearer {create_access_token({'sub': BOSS})}"}
    run = client.post("/api/admin/horoscope/run", headers=h)
    assert run.status_code == 200 and db.query(Horoscope).count() == 36
    item = db.query(Horoscope).filter_by(period="DIARIO", sign="aries").one()
    assert item.status == "RASCUNHO" and client.get("/api/public/horoscope/diario/aries").status_code == 404  # Jev sem chave
    assert client.post(f"/api/admin/horoscope/{item.id}/publish", headers=h).json()["status"] == "PUBLICADO"
    assert client.get("/api/public/horoscope/diario/aries").status_code == 200
    assert client.post(f"/api/admin/horoscope/{item.id}/unpublish", headers=h).json()["status"] == "DESPUBLICADO"
    assert client.get("/api/public/horoscope/diario/aries").status_code == 404
    assert client.get("/api/public/horoscope/diario").json()["signs"] == []


def test_calendario_diario_todo_dia_semanal_na_segunda_mensal_no_dia_1(ctx):
    """Sex 30/10, sáb 31/10, dom 01/11 e seg 02/11: cada dia só cria o que a data pede."""
    client, db = ctx
    dias = [date(2026, 10, 30), date(2026, 10, 31), date(2026, 11, 1), date(2026, 11, 2)]
    criadas = []
    for d in dias:
        criadas.append({r["period"]: r["created"] for r in pipeline.run_all(db, d, verify=APROVA)})
    assert criadas == [
        {"DIARIO": 12, "SEMANAL": 12, "MENSAL": 12},  # primeira rodada: já nasce com o semanal e o mensal
        {"DIARIO": 12, "SEMANAL": 0, "MENSAL": 0},    # sábado: só o diário
        {"DIARIO": 12, "SEMANAL": 0, "MENSAL": 12},   # dia 1 (domingo): diário e o mensal novo
        {"DIARIO": 12, "SEMANAL": 12, "MENSAL": 0},   # segunda: diário e o semanal novo
    ]
    chaves = lambda p: sorted({h.period_key for h in db.query(Horoscope).filter_by(period=p)})  # noqa: E731
    assert chaves("MENSAL") == ["2026-10", "2026-11"] and chaves("SEMANAL") == ["2026-W44", "2026-W45"]
    assert len(chaves("DIARIO")) == 4  # as edições passadas continuam guardadas


def test_paginas_mostram_a_edicao_mais_recente_e_as_antigas_ficam_para_tras(ctx):
    client, db = ctx
    pipeline.ensure_period(db, "DIARIO", date(2026, 10, 30), verify=APROVA)
    pipeline.ensure_period(db, "DIARIO", date(2026, 10, 31), verify=APROVA)
    assert client.get("/api/public/horoscope/diario").json()["label"] == "31/10/2026"
    assert client.get("/api/public/horoscope/diario/libra").json()["period_label"] == "31/10/2026"
    assert db.query(Horoscope).filter_by(period="DIARIO", sign="libra").count() == 2
