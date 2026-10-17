"""Mini mapas do blog: validação, captação do lead, e-mail em segundo plano e listagem só para admin."""
import re

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api import readings  # noqa: E402
from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.core.rate_limit import SlidingWindowLimiter  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import ReadingLead, User  # noqa: E402
from app.services import email_service, jev_service, mini_reading  # noqa: E402

BOSS = "chefe.leads@example.com"
NUM = {"name": "Maria da Silva", "email": "maria@leads.example.com", "birth_date": "1990-05-17",
       "marketing_consent": True, "source": "blog-sidebar"}
ASTRAL = {**NUM, "birth_time": "14:30", "latitude": -23.55, "longitude": -46.63, "birth_place": "São Paulo, SP"}


@pytest.fixture()
def ctx(monkeypatch):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.query(ReadingLead).delete()
    db.query(User).filter(User.email == BOSS).delete()
    db.commit()
    sent = []
    monkeypatch.setattr(email_service, "send_email", lambda to, subject, html, headers=None: sent.append((to, subject, html)) or True)
    monkeypatch.setattr(jev_service, "enabled", lambda: False)
    monkeypatch.setattr(readings, "_ip_limiter", SlidingWindowLimiter(max_calls=100, window_seconds=60))
    monkeypatch.setattr(readings, "_email_limiter", SlidingWindowLimiter(max_calls=100, window_seconds=60))
    monkeypatch.setattr(settings, "ADMIN_EMAILS", BOSS)
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app), db, sent
    app.dependency_overrides.pop(get_db, None)
    db.close()


def solve(client):
    """Pede a conta ao servidor e a resolve como uma pessoa faria."""
    c = client.get("/api/readings/challenge").json()
    answer = {"+": c["a"] + c["b"], "-": c["a"] - c["b"], "×": c["a"] * c["b"]}[c["op"]]
    return {"challenge_token": c["token"], "challenge_answer": answer}


def post(client, path, body, **extra):
    return client.post(path, json={**body, **solve(client), **extra})


def admin_head(db):
    db.add(User(email=BOSS, name="Chefe", is_active=True, email_verified=True))
    db.commit()
    return {"Authorization": f"Bearer {create_access_token({'sub': BOSS})}"}


def confirm(client, sent, index=-1):
    """Clica no link do e-mail de confirmação (extrai l e t do HTML enviado)."""
    m = re.search(r"/api/readings/confirm\?l=(\d+)&amp;t=([0-9a-f]+)", sent[index][2])
    return client.get("/api/readings/confirm", params={"l": m.group(1), "t": m.group(2)})


def test_pedido_so_envia_confirmacao_e_ainda_nao_e_lead(ctx):
    client, db, sent = ctx
    r = post(client, "/api/readings/numerology", NUM)
    assert r.status_code == 202
    assert len(sent) == 1 and "Confirme seu e-mail" in sent[0][1] and "Caminho do Destino" not in sent[0][2]
    lead = db.query(ReadingLead).one()
    assert lead.confirmed_at is None and lead.email_sent is True
    h = admin_head(db)
    assert client.get("/api/admin/leads", headers=h).json()["total"] == 0


def test_confirmar_envia_o_mapa_uma_vez_e_vira_lead(ctx):
    client, db, sent = ctx
    post(client, "/api/readings/numerology", NUM)
    assert confirm(client, sent).status_code == 200
    assert len(sent) == 2 and "Caminho do Destino" in sent[1][2] and sent[1][0] == NUM["email"]
    db.expire_all()
    lead = db.query(ReadingLead).one()
    assert (lead.kind, lead.marketing_consent, lead.source) == ("NUMEROLOGIA", True, "blog-sidebar")
    assert lead.confirmed_at is not None
    assert confirm(client, sent, 0).status_code == 200 and len(sent) == 2  # segundo clique não reenvia
    assert client.get("/api/admin/leads", headers=admin_head(db)).json()["total"] == 1


def test_token_invalido_nao_confirma_nem_envia(ctx):
    client, db, sent = ctx
    post(client, "/api/readings/numerology", NUM)
    lead = db.query(ReadingLead).one()
    r = client.get("/api/readings/confirm", params={"l": lead.id, "t": "0" * 64})
    assert r.status_code == 400 and len(sent) == 1
    db.expire_all()
    assert db.query(ReadingLead).one().confirmed_at is None


def test_astral_com_hora_envia_sol_lua_e_ascendente_apos_confirmar(ctx):
    client, db, sent = ctx
    assert post(client, "/api/readings/astral", ASTRAL).status_code == 202
    confirm(client, sent)
    html = sent[1][2]
    assert "Seu Sol" in html and "Sua Lua" in html and "Seu Ascendente" in html


def test_astral_sem_hora_omite_ascendente_e_avisa(ctx):
    client, db, sent = ctx
    body = {k: v for k, v in ASTRAL.items() if k != "birth_time"}
    assert post(client, "/api/readings/astral", body).status_code == 202
    confirm(client, sent)
    html = sent[1][2]
    assert "Seu Ascendente" not in html and "Sem a hora de nascimento" in html


@pytest.mark.parametrize("campo,valor", [
    ("name", "Asdf123"), ("name", "A"), ("email", "alguem@gmial.com"), ("email", "x@mailinator.com"),
    ("birth_date", "2999-01-01"), ("birth_date", "1800-01-01"),
])
def test_dados_invalidos_sao_recusados(ctx, campo, valor):
    client, db, sent = ctx
    r = post(client, "/api/readings/numerology", {**NUM, campo: valor})
    assert r.status_code == 422 and sent == [] and db.query(ReadingLead).count() == 0


def test_nome_recusado_pelo_jev_nao_gera_lead(ctx, monkeypatch):
    client, db, sent = ctx
    monkeypatch.setattr(jev_service, "check_name", lambda n: False)
    assert post(client, "/api/readings/numerology", NUM).status_code == 422
    assert sent == [] and db.query(ReadingLead).count() == 0


def test_limite_por_email(ctx, monkeypatch):
    client, db, sent = ctx
    monkeypatch.setattr(readings, "_email_limiter", SlidingWindowLimiter(max_calls=1, window_seconds=60))
    assert post(client, "/api/readings/numerology", NUM).status_code == 202
    assert post(client, "/api/readings/numerology", NUM).status_code == 429


def test_nome_vai_escapado_no_email():
    _, html = mini_reading.render_email("NUMEROLOGIA", "<b>Eva</b>", [{"titulo": "X", "numero": 1, "texto": "<i>t</i>"}])
    assert "<b>Eva" not in html and "&lt;b&gt;Eva" in html and "<i>t</i>" not in html


def test_leads_so_para_admin_e_csv_so_confirmados_com_consentimento(ctx):
    client, db, sent = ctx
    post(client, "/api/readings/numerology", NUM)
    confirm(client, sent)
    post(client, "/api/readings/numerology", {**NUM, "email": "nao@leads.example.com", "marketing_consent": False})
    confirm(client, sent)
    post(client, "/api/readings/numerology", {**NUM, "email": "pendente@leads.example.com"})  # não confirmou
    assert client.get("/api/admin/leads").status_code in (401, 403)
    h = admin_head(db)
    assert client.get("/api/admin/leads", headers=h).json()["total"] == 2
    csv_text = client.get("/api/admin/leads.csv", headers=h).text
    assert NUM["email"] in csv_text
    assert "nao@leads.example.com" not in csv_text and "pendente@leads.example.com" not in csv_text


def test_conta_errada_nao_gera_lead_nem_envia(ctx):
    client, db, sent = ctx
    errada = solve(client)
    errada["challenge_answer"] += 1
    r = client.post("/api/readings/numerology", json={**NUM, **errada})
    assert r.status_code == 422 and "conta" in r.json()["detail"]
    assert sent == [] and db.query(ReadingLead).count() == 0


def test_sem_conta_o_pedido_e_recusado(ctx):
    client, db, sent = ctx
    assert client.post("/api/readings/numerology", json=NUM).status_code == 422
    assert sent == []


def test_a_mesma_conta_nao_vale_duas_vezes(ctx):
    client, db, sent = ctx
    conta = solve(client)
    assert client.post("/api/readings/numerology", json={**NUM, **conta}).status_code == 202
    assert client.post("/api/readings/numerology", json={**NUM, "email": "outra@leads.example.com", **conta}).status_code == 422


def test_conta_expirada_e_recusada(ctx, monkeypatch):
    client, db, sent = ctx
    conta = solve(client)
    monkeypatch.setattr(readings.time, "time", lambda: 9_999_999_999)
    assert client.post("/api/readings/numerology", json={**NUM, **conta}).status_code == 422


def test_resposta_nao_vai_no_desafio(ctx):
    client, db, sent = ctx
    c = client.get("/api/readings/challenge").json()
    assert set(c) == {"a", "b", "op", "token"}


@pytest.mark.parametrize("kind,trecho", [("ASTRAL", "Revolução Solar"), ("NUMEROLOGIA", "Relatório numerológico completo")])
def test_amostra_explica_a_versao_completa_para_assinantes(kind, trecho):
    _, html = mini_reading.render_email(kind, "Eva", [{"titulo": "X", "numero": 1, "signo": "Áries", "texto": "t"}])
    assert "só uma amostra grátis" in html and "quem assina" in html and trecho in html
    assert "Assinar e ver meu mapa completo" in html


def test_pagina_de_confirmacao_volta_para_o_site_configurado(ctx, monkeypatch):
    client, db, sent = ctx
    monkeypatch.setattr(settings, "SITE_URL", "http://localhost:3001")
    post(client, "/api/readings/numerology", NUM)
    page = confirm(client, sent).text
    assert 'href="http://localhost:3001/blog"' in page
