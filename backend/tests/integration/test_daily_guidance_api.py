"""
Teste de cima para baixo: rota HTTP -> serviço -> efemérides reais -> banco -> resposta.
Precisa das dependências do app (ephem/swisseph); fica de fora onde elas não existem.
"""
import json
from datetime import datetime

import pytest

pytest.importorskip("swisseph")
pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.dependencies import require_user  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import BirthChart, DailyGuidance, User  # noqa: E402
from app.services.astrology_calculator import ZODIAC_SIGNS  # noqa: E402
from app.services.daily_dashboard import to_ten  # noqa: E402
from app.services.daily_scoring import ELEMENT_BY_SIGN  # noqa: E402

THEMES = {"amor", "trabalho", "dinheiro", "emocao", "comunicacao", "energia"}


@pytest.fixture()
def client_user():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    user = User(email="guidance-test@example.com", name="Teste", is_active=True, email_verified=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    db.add(BirthChart(user_id=user.id, name="Teste", birth_date=datetime(1990, 8, 15), birth_time="14:30",
                      birth_place="Fortaleza", latitude=-3.73, longitude=-38.52, sun_sign="Leão",
                      moon_sign="Peixes", ascendant_sign="Virgem", is_primary=True))
    db.commit()
    app.dependency_overrides[require_user] = lambda: user
    app.dependency_overrides[get_db] = lambda: db
    yield TestClient(app), user, db
    app.dependency_overrides.clear()
    db.query(DailyGuidance).filter_by(user_id=user.id).delete()
    db.query(BirthChart).filter_by(user_id=user.id).delete()
    db.query(User).filter_by(id=user.id).delete()
    db.commit()
    db.close()


def test_leitura_do_dia_completa(client_user):
    client, _, _ = client_user
    r = client.get("/api/daily-guidance", params={"date": "2026-10-16"})
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["date"] == "2026-10-16"
    assert body["personal"]["day"] == 5  # 1990-08-15: ano 6, mês 7, dia 16 -> 5
    assert set(body["themes"]) == THEMES and set(body["labels"]) == THEMES
    assert all(-1 <= v <= 1 for v in body["themes"].values())
    assert body["texto"]["clima"] and body["texto"]["acoes"]
    assert body["texto"]["gerado_por"] in ("ia", "modelo")
    _confere_bloco_dashboard(body)


def _confere_bloco_dashboard(body):
    dash = body["dashboard"]
    moon = dash["moon"]
    assert moon["sign"] == body["sky"]["moon_sign"]
    assert moon["phase"] == body["sky"]["moon_phase"]
    assert moon["element"] == ELEMENT_BY_SIGN.get(body["sky"]["moon_sign"])
    assert 0 <= dash["energy"]["score"] <= 10 and dash["energy"]["label"]
    assert set(dash["areas"]) == {"amor", "carreira", "saude", "familia"}
    assert all(0 <= a["score"] <= 10 and a["label"] for a in dash["areas"].values())
    assert dash["areas"]["amor"]["score"] == to_ten(body["themes"]["amor"])
    assert dash["areas"]["carreira"]["score"] == to_ten((body["themes"]["trabalho"] + body["themes"]["dinheiro"]) / 2)
    assert [p["planet"] for p in dash["planets"]] == ["Mercúrio", "Vênus", "Marte", "Júpiter"]
    assert all(p["sign"] in ZODIAC_SIGNS and isinstance(p["retrograde"], bool) for p in dash["planets"])
    assert dash["planets"][0]["retrograde"] == body["sky"]["mercury_retrograde"]


def test_segunda_chamada_vem_do_cache_e_nao_duplica(client_user):
    client, user, db = client_user
    first = client.get("/api/daily-guidance", params={"date": "2026-10-16"}).json()
    row = db.query(DailyGuidance).filter_by(user_id=user.id).one()
    hash_gravado = row.input_hash
    second = client.get("/api/daily-guidance", params={"date": "2026-10-16"}).json()
    assert first["texto"] == second["texto"]
    assert "dashboard" in second and second["dashboard"] == first["dashboard"]
    db.refresh(row)
    assert row.input_hash == hash_gravado
    assert "dashboard" not in json.loads(row.payload)
    assert db.query(DailyGuidance).filter_by(user_id=user.id).count() == 1


def test_feedback_grava_e_volta_na_leitura(client_user):
    client, _, _ = client_user
    client.get("/api/daily-guidance", params={"date": "2026-10-16"})
    ok = client.post("/api/daily-guidance/feedback", json={"date": "2026-10-16", "helpful": True})
    assert ok.status_code == 200 and ok.json() == {"ok": True}
    again = client.get("/api/daily-guidance", params={"date": "2026-10-16"}).json()
    assert again["helpful"] is True


def test_feedback_sem_leitura_da_404(client_user):
    client, _, _ = client_user
    r = client.post("/api/daily-guidance/feedback", json={"date": "2026-10-17", "helpful": False})
    assert r.status_code == 404


def test_semana_traz_sete_dias(client_user):
    client, _, _ = client_user
    r = client.get("/api/daily-guidance/week", params={"date": "2026-10-16"})
    assert r.status_code == 200, r.text
    days = r.json()["days"]
    assert [d["date"] for d in days][0] == "2026-10-16" and len(days) == 7
    assert all(set(d["themes"]) == THEMES for d in days)


def test_data_invalida_e_fora_do_intervalo(client_user):
    client, _, _ = client_user
    assert client.get("/api/daily-guidance", params={"date": "16/10/2026"}).status_code == 422
    assert client.get("/api/daily-guidance", params={"date": "2040-01-01"}).status_code == 422


def test_sem_mapa_da_404(client_user):
    client, user, db = client_user
    db.query(BirthChart).filter_by(user_id=user.id).delete()
    db.commit()
    assert client.get("/api/daily-guidance").status_code == 404


def test_exige_login():
    app.dependency_overrides.clear()
    assert TestClient(app).get("/api/daily-guidance").status_code == 401


# ---------------------------------------------------------------- resumo diário por e-mail
from app.core.config import settings  # noqa: E402
from app.models.database import DailyEmailPref  # noqa: E402
from app.services import daily_email_service as des  # noqa: E402


def test_email_desligado_por_padrao_e_liga_desliga(client_user):
    client, user, db = client_user
    assert client.get("/api/daily-guidance/email").json() == {"enabled": False}
    assert client.put("/api/daily-guidance/email", json={"enabled": True}).json() == {"enabled": True}
    assert client.get("/api/daily-guidance/email").json() == {"enabled": True}
    assert client.put("/api/daily-guidance/email", json={"enabled": False}).json() == {"enabled": False}
    assert client.get("/api/daily-guidance/email").json() == {"enabled": False}
    db.query(DailyEmailPref).filter_by(user_id=user.id).delete()
    db.commit()


def test_descadastro_em_um_clique_so_com_token_valido(client_user):
    client, user, db = client_user
    client.put("/api/daily-guidance/email", json={"enabled": True})
    bad = client.post(f"/api/daily-guidance/email/unsubscribe?u={user.id}&t=errado")
    assert bad.status_code == 400
    assert client.get("/api/daily-guidance/email").json()["enabled"] is True
    tok = des.unsubscribe_token(user.id)
    page = client.get(f"/api/daily-guidance/email/unsubscribe?u={user.id}&t={tok}")
    assert page.status_code == 200 and "Confirmar" in page.text
    assert client.get("/api/daily-guidance/email").json()["enabled"] is True  # GET não descadastra
    ok = client.post(f"/api/daily-guidance/email/unsubscribe?u={user.id}&t={tok}")
    assert ok.status_code == 200
    assert client.get("/api/daily-guidance/email").json()["enabled"] is False
    db.query(DailyEmailPref).filter_by(user_id=user.id).delete()
    db.commit()


def test_job_exige_segredo(client_user, monkeypatch):
    client, _, _ = client_user
    monkeypatch.setattr(settings, "CRON_SECRET", "")
    assert client.post("/api/daily-guidance/email/run").status_code == 503
    monkeypatch.setattr(settings, "CRON_SECRET", "segredo-de-teste")
    assert client.post("/api/daily-guidance/email/run").status_code == 401
    assert client.post("/api/daily-guidance/email/run", headers={"X-Cron-Secret": "outro"}).status_code == 401


def test_envio_em_lote_so_para_quem_ligou_uma_vez_por_dia(client_user):
    from datetime import date
    from app.services.daily_guidance_service import get_guidance
    client, user, db = client_user
    sent = []

    def fake_send(to, subject, body, headers):
        sent.append((to, headers))
        return True

    today = date(2026, 10, 16)
    gg = lambda d, uid, chart, day: get_guidance(d, uid, chart, day)
    # sem preferência: ninguém recebe
    assert des.run_daily_emails(db, today, gg, fake_send)["sent"] == 0
    client.put("/api/daily-guidance/email", json={"enabled": True})
    first = des.run_daily_emails(db, today, gg, fake_send)
    again = des.run_daily_emails(db, today, gg, fake_send)  # no mesmo dia não repete
    assert first["sent"] == 1 and again["sent"] == 0
    assert sent[0][0] == user.email and "List-Unsubscribe" in sent[0][1]
    # falha de envio não marca como enviado: tenta de novo no dia seguinte
    from datetime import timedelta
    nxt = today + timedelta(days=1)
    assert des.run_daily_emails(db, nxt, gg, lambda *a: False)["failed"] == 1
    assert des.run_daily_emails(db, nxt, gg, fake_send)["sent"] == 1
    db.query(DailyEmailPref).filter_by(user_id=user.id).delete()
    db.commit()


def test_ceu_de_hoje_e_publico_e_completo():
    app.dependency_overrides.clear()
    r = TestClient(app).get("/api/public/sky-today")  # sem login
    assert r.status_code == 200, r.text
    d = r.json()
    assert len(d["positions"]) == 10 and d["moon"]["sign"] and d["moon"]["phase"]
    assert 1 <= d["universal_day"] <= 33 and isinstance(d["aspects"], list)
    assert all(a["orb"] <= 6 for a in d["aspects"])


def test_calendario_devolve_dias_a_partir_de_hoje_e_valida_limites(client_user):
    client, _, _ = client_user
    r = client.get("/api/daily-guidance/calendar", params={"days": 35})
    assert r.status_code == 200, r.text
    body = r.json()
    assert len(body["days"]) == 35 and body["days"][0]["date"] == body["start"]
    d = body["days"][0]
    assert set(d["themes"]) == THEMES and d["moon_sign"] and 1 <= d["personal_day"] <= 33
    assert client.get("/api/daily-guidance/calendar", params={"days": 3}).status_code == 422
    assert client.get("/api/daily-guidance/calendar", params={"days": 90}).status_code == 422
