"""Boas-vindas: aparecem até o usuário vê-las; o aviso é gravado uma vez e vale para qualquer plano (inclusive o gratuito)."""
import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import User  # noqa: E402

DOMAIN = "@boasvindas.example.com"


@pytest.fixture()
def db():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(User).filter(User.email.like(f"%{DOMAIN}")).delete(synchronize_session=False)
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def make_user(db, nome="nova", **kw):
    user = User(email=f"{nome}{DOMAIN}", name=nome, is_active=True, email_verified=True, **kw)
    db.add(user)
    db.commit()
    return user, {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


client = TestClient(app)


def test_usuario_novo_ainda_nao_viu_as_boas_vindas(db):
    _, head = make_user(db)
    assert client.get("/api/auth/me", headers=head).json()["welcome_seen_at"] is None


def test_marcar_como_visto_grava_a_data_e_o_me_passa_a_mostrar(db):
    _, head = make_user(db)
    r = client.post("/api/auth/welcome-seen", headers=head)

    assert r.status_code == 200 and r.json()["welcome_seen_at"]
    assert client.get("/api/auth/me", headers=head).json()["welcome_seen_at"] == r.json()["welcome_seen_at"]


def test_marcar_de_novo_nao_muda_a_data(db):
    _, head = make_user(db)
    primeira = client.post("/api/auth/welcome-seen", headers=head).json()["welcome_seen_at"]
    assert client.post("/api/auth/welcome-seen", headers=head).json()["welcome_seen_at"] == primeira


def test_plano_gratuito_marca_sem_esbarrar_no_bloqueio_de_pagamento(db):
    _, head = make_user(db, plan="free")
    assert client.post("/api/auth/welcome-seen", headers=head).status_code == 200


def test_sem_login_e_401(db):
    assert client.post("/api/auth/welcome-seen").status_code == 401
