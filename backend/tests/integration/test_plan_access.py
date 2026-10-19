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


from app.services.paywall import PAYWALL_DETAIL

client = TestClient(app)


@pytest.mark.parametrize("path", ["/api/solar-return/interpretation", "/api/synastry/interpretation"])
def test_recursos_do_completo_exigem_pagamento(db, path):
    for plan in ("essencial",):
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


@pytest.mark.parametrize("path", ["/api/numerology/interpretation", "/api/solar-return/interpretation", "/api/interpretation/planet"])
def test_plano_gratuito_e_bloqueado_em_qualquer_recurso(db, path):
    user = make_user(db, "gratis", plan="free")
    response = client.post(path, json={}, headers=head(user))
    assert response.status_code == 402 and response.json()["detail"] == PAYWALL_DETAIL


def test_plano_gratuito_ainda_ve_planos_e_o_proprio_acesso(db):
    user = make_user(db, "vitrine", plan="free")
    me = client.get("/api/billing/me", headers=head(user))
    assert me.status_code == 200 and me.json()["acesso"] is False
    assert client.get("/api/admin/status", headers=head(user)).json() == {"is_admin": False}


def test_premium_admin_e_assinante_tem_acesso(db):
    for nome, kw in (("prem", {"is_premium": True}), ("adm", {"is_admin": True}), ("ess", {"plan": "essencial"})):
        user = make_user(db, nome, **kw)
        assert client.get("/api/billing/me", headers=head(user)).json()["acesso"] is True


def test_assinatura_vencida_volta_a_ser_bloqueada(db):
    from datetime import datetime, timedelta, timezone
    user = make_user(db, "vencida", plan="essencial", plan_until=datetime.now(timezone.utc) - timedelta(days=1))
    assert client.get("/api/billing/me", headers=head(user)).json()["acesso"] is False


def test_cota_do_plano_esgotada(db):
    user = make_user(db, "esgotou", plan="essencial")
    db.add(AiUsage(user_id=user.id, period=month_period(), used=30))
    db.commit()
    response = client.post("/api/numerology/interpretation", json={}, headers=head(user))
    assert response.status_code == 402
    assert "30 interpretações" in response.json()["detail"]


def test_cota_com_saldo_passa(db):
    user = make_user(db, "saldo", plan="essencial")
    db.add(AiUsage(user_id=user.id, period=month_period(), used=29))
    db.commit()
    assert client.post("/api/numerology/interpretation", json={}, headers=head(user)).status_code != 402
