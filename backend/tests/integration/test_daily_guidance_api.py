"""
Teste de cima para baixo: rota HTTP -> serviço -> efemérides reais -> banco -> resposta.
Precisa das dependências do app (ephem/swisseph); fica de fora onde elas não existem.
"""
from datetime import datetime

import pytest

pytest.importorskip("ephem")
pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.dependencies import require_user  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import BirthChart, DailyGuidance, User  # noqa: E402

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


def test_segunda_chamada_vem_do_cache_e_nao_duplica(client_user):
    client, user, db = client_user
    first = client.get("/api/daily-guidance", params={"date": "2026-10-16"}).json()
    second = client.get("/api/daily-guidance", params={"date": "2026-10-16"}).json()
    assert first["texto"] == second["texto"]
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
