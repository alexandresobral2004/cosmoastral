"""Acesso pago às interpretações de IA: plano mínimo por recurso e cota mensal (sem rede)."""
import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import AiUsage, User  # noqa: E402
from app.services.chat_service import month_period  # noqa: E402

DOMAIN = "@plano.example.com"


@pytest.fixture()
def db():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(AiUsage).delete()
    session.query(User).filter(User.email.like(f"%{DOMAIN}")).delete(synchronize_session=False)
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def make_user(db, nome, **kw):
    user = User(email=f"{nome}{DOMAIN}", name=nome, is_active=True, email_verified=True, **kw)
    db.add(user)
    db.commit()
    return user


def head(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


client = TestClient(app)


@pytest.mark.parametrize("path", ["/api/solar-return/interpretation", "/api/synastry/interpretation"])
def test_recursos_do_completo_exigem_pagamento(db, path):
    for plan in ("free", "essencial"):
        user = make_user(db, f"u-{plan}", plan=plan)
        response = client.post(path, json={}, headers=head(user))
        assert response.status_code == 402
        assert "Completo" in response.json()["detail"]
        db.delete(user)
        db.commit()


@pytest.mark.parametrize("path", ["/api/solar-return/interpretation", "/api/synastry/interpretation"])
def test_premium_liberado_pelo_administrador_passa(db, path):
    user = make_user(db, "premium", plan="free", is_premium=True)
    assert client.post(path, json={}, headers=head(user)).status_code != 402  # chega à validação do corpo (422)


def test_cota_do_plano_gratuito_esgotada(db):
    user = make_user(db, "gratis", plan="free")
    db.add(AiUsage(user_id=user.id, period=month_period(), used=3))
    db.commit()
    response = client.post("/api/numerology/interpretation", json={}, headers=head(user))
    assert response.status_code == 402
    assert "3 interpretações" in response.json()["detail"]


def test_cota_com_saldo_passa(db):
    user = make_user(db, "saldo", plan="free")
    db.add(AiUsage(user_id=user.id, period=month_period(), used=2))
    db.commit()
    assert client.post("/api/numerology/interpretation", json={}, headers=head(user)).status_code != 402


def test_administrador_vale_mestre(db):
    user = make_user(db, "admin", plan="free", is_admin=True)
    assert client.post("/api/solar-return/interpretation", json={}, headers=head(user)).status_code != 402
