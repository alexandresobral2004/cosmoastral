"""
Cada usuário vê (e baixa) só o próprio mapa: rota HTTP -> token -> mapa do usuário -> Swiss Ephemeris.
"""
from datetime import datetime

import pytest

pytest.importorskip("swisseph")
pytest.importorskip("kerykeion")
pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import BirthChart, User  # noqa: E402


def _user(db, email, birth, time, lat, lon, place):
    user = User(email=email, name=email.split("@")[0], is_active=True, email_verified=True)
    db.add(user)
    db.commit()
    db.refresh(user)
    db.add(BirthChart(user_id=user.id, name=user.name, birth_date=birth, birth_time=time, birth_place=place,
                      latitude=lat, longitude=lon, sun_sign="x", moon_sign="x", ascendant_sign="x", is_primary=True))
    db.commit()
    return user


@pytest.fixture()
def world():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    app.dependency_overrides[get_db] = lambda: db
    # usuário A: mapa de referência do Astro.com (Sobral, 08/09/2017 11:48); usuário B: outro nascimento
    a = _user(db, "wheel-a@example.com", datetime(2017, 9, 8), "11:48", -3.686111, -40.349722, "Sobral")
    b = _user(db, "wheel-b@example.com", datetime(1990, 3, 5), "10:00", -23.55, -46.63, "São Paulo")
    sem_mapa = User(email="wheel-c@example.com", name="c", is_active=True, email_verified=True)
    db.add(sem_mapa)
    db.commit()
    yield TestClient(app), a, b, sem_mapa
    app.dependency_overrides.clear()
    for u in (a, b, sem_mapa):
        db.query(BirthChart).filter_by(user_id=u.id).delete()
        db.query(User).filter_by(id=u.id).delete()
    db.commit()
    db.close()


def _get(client, user=None, token=None):
    headers = {}
    if user is not None:
        headers["Authorization"] = f"Bearer {create_access_token({'sub': user.email})}"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return client.get("/api/auth/birth-chart/wheel", headers=headers)


def test_usuario_ve_o_proprio_mapa_completo(world):
    client, a, _, _ = world
    r = _get(client, a)
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["house_system"] == "Placidus" and len(d["houses"]) == 12 and len(d["planets"]) == 12
    meta = d["meta"]
    assert meta["utc_time"] == "14:48" and meta["sidereal_time"] == "11:18:01"
    assert meta["sun_sign"] == "Virgem" and meta["ascendant_sign"] == "Sagitário"
    assert {p["name"] for p in d["planets"]} >= {"Sol", "Lua", "Nodo Norte", "Quíron"}
    assert all("applying" in asp for asp in d["aspects"])
    assert any(asp["applying"] is True for asp in d["aspects"]) and any(asp["applying"] is False for asp in d["aspects"])


def test_cada_usuario_recebe_so_o_seu_mapa(world):
    client, a, b, _ = world
    da, db_ = _get(client, a).json(), _get(client, b).json()
    assert da["meta"]["sun_sign"] == "Virgem" and db_["meta"]["sun_sign"] == "Peixes"
    assert da["ascendant"] != db_["ascendant"]
    assert da["meta"]["utc_time"] != db_["meta"]["utc_time"]


def test_sem_login_token_invalido_e_sem_mapa(world):
    client, _, _, sem_mapa = world
    assert _get(client).status_code == 401
    assert _get(client, token="lixo").status_code == 401
    assert _get(client, sem_mapa).status_code == 404
