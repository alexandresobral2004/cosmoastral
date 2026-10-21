"""Confirmação do cadastro por código enviado ao e-mail: validade, tentativas, reenvio e novo cadastro."""
from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.api.auth import CODE_MAX_ATTEMPTS
from app.core.config import settings
from app.core.database import SessionLocal
from app.main import app
from app.models.database import BirthChart, PendingRegistration, User
from app.services.email_service import CODE_TTL_MINUTES

EMAIL = "confirma@cadastro.example.com"
DATA = {
    "email": EMAIL, "password": "senha123456", "name": "Pessoa Teste",
    "birth_data": {"name": "Pessoa Teste", "birth_date": "1990-01-15T00:00:00", "birth_time": "14:30",
                   "birth_place": "São Paulo, Brasil", "latitude": -23.5505, "longitude": -46.6333},
}


@pytest.fixture()
def sent(monkeypatch):
    """Liga a confirmação e guarda os códigos que seriam enviados por e-mail."""
    monkeypatch.setattr(settings, "EMAIL_VERIFICATION_ENABLED", True)
    codes = []
    monkeypatch.setattr("app.api.auth.send_verification_email", lambda email, code, name: codes.append(code))
    with SessionLocal() as db:
        db.query(PendingRegistration).filter_by(email=EMAIL).delete()
        for user in db.query(User).filter_by(email=EMAIL).all():
            db.query(BirthChart).filter_by(user_id=user.id).delete()
            db.delete(user)
        db.commit()
    return codes


def pending():
    with SessionLocal() as db:
        return db.query(PendingRegistration).filter_by(email=EMAIL).one()


def verify(c, code):
    return c.post("/api/auth/verify-email", json={"email": EMAIL, "code": code})


def test_cadastro_envia_codigo_que_vale_5_minutos_e_cria_a_conta(sent):
    c = TestClient(app)
    r = c.post("/api/auth/register", json=DATA)
    assert r.status_code == 200 and r.json()["requires_verification"] is True and len(sent) == 1
    assert CODE_TTL_MINUTES == 5
    restante = pending().verification_code_expires - datetime.now()
    assert timedelta(minutes=4) < restante <= timedelta(minutes=5)
    assert verify(c, sent[0]).status_code == 200
    with SessionLocal() as db:
        assert db.query(User).filter_by(email=EMAIL).one().email_verified


def test_errar_demais_invalida_o_codigo_e_o_reenvio_libera_outro(sent):
    c = TestClient(app)
    c.post("/api/auth/register", json=DATA)
    errado = "000000" if sent[0] != "000000" else "111111"
    for _ in range(CODE_MAX_ATTEMPTS - 1):
        assert verify(c, errado).json()["detail"] == "Código inválido"
    assert "tentativas" in verify(c, errado).json()["detail"]
    # nem o código certo vale depois disso
    assert verify(c, sent[0]).status_code == 400
    assert c.post("/api/auth/resend-verification", json={"email": EMAIL}).status_code == 200
    assert pending().failed_attempts == 0
    assert verify(c, sent[-1]).status_code == 200


def test_codigo_vencido_pede_novo_e_cadastrar_de_novo_substitui_o_pendente(sent):
    c = TestClient(app)
    c.post("/api/auth/register", json=DATA)
    with SessionLocal() as db:
        db.query(PendingRegistration).filter_by(email=EMAIL).update(
            {PendingRegistration.verification_code_expires: datetime.now() - timedelta(seconds=1)})
        db.commit()
    assert "expirado" in verify(c, sent[0]).json()["detail"]
    # cadastrar de novo não trava: sai um código novo
    assert c.post("/api/auth/register", json=DATA).status_code == 200 and len(sent) == 2
    assert verify(c, sent[1]).status_code == 200
