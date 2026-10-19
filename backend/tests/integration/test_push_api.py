"""Push: cadastro do aparelho pela API (só logado) e envio diário (uma vez por dia, remove aparelho morto)."""
from datetime import date, datetime

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import BirthChart, PushSubscription, User  # noqa: E402
from app.services import push_service  # noqa: E402

SUB = {"endpoint": "https://fcm.googleapis.com/fcm/send/abc123def456ghi789", "keys": {"p256dh": "BPk" + "x" * 40, "auth": "a" * 16}}


@pytest.fixture()
def db():
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(PushSubscription).delete()
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def make_user(db, email="push@example.com", chart=True):
    user = db.query(User).filter_by(email=email).first()
    if not user:
        user = User(email=email, name="Maria Souza", is_active=True, email_verified=True, is_premium=True)
        db.add(user)
        db.commit()
        db.refresh(user)
    if chart and not db.query(BirthChart).filter_by(user_id=user.id).first():
        db.add(BirthChart(user_id=user.id, name="Maria", birth_date=datetime(1990, 3, 5), birth_time="10:00", birth_place="SP",
                          latitude=-23.5, longitude=-46.6, sun_sign="x", moon_sign="x", ascendant_sign="x", is_primary=True))
        db.commit()
    return user, {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


def test_chave_publica_so_com_push_configurado(monkeypatch):
    client = TestClient(app)
    monkeypatch.setattr(settings, "VAPID_PUBLIC_KEY", "")
    assert client.get("/api/push/public-key").status_code == 503
    monkeypatch.setattr(settings, "VAPID_PUBLIC_KEY", "pub")
    monkeypatch.setattr(settings, "VAPID_PRIVATE_KEY", "priv")
    assert client.get("/api/push/public-key").json() == {"key": "pub"}


def test_cadastro_exige_login_valida_e_nao_duplica(db):
    client = TestClient(app)
    assert client.post("/api/push/subscribe", json=SUB).status_code == 401
    user, headers = make_user(db)
    assert client.post("/api/push/subscribe", json={**SUB, "endpoint": "http://inseguro.example/x" * 3}, headers=headers).status_code == 422
    assert client.post("/api/push/subscribe", json=SUB, headers=headers).json() == {"subscribed": True}
    assert client.post("/api/push/subscribe", json=SUB, headers=headers).status_code == 200  # repetir é seguro
    assert db.query(PushSubscription).count() == 1
    assert client.post("/api/push/unsubscribe", json={"endpoint": SUB["endpoint"]}, headers=headers).json() == {"subscribed": False}
    assert db.query(PushSubscription).count() == 0


def test_um_usuario_nao_remove_o_aparelho_de_outro(db):
    client = TestClient(app)
    dono, h_dono = make_user(db, "dono@example.com")
    _, h_outro = make_user(db, "outro@example.com")
    client.post("/api/push/subscribe", json=SUB, headers=h_dono)
    client.post("/api/push/unsubscribe", json={"endpoint": SUB["endpoint"]}, headers=h_outro)
    assert db.query(PushSubscription).filter_by(user_id=dono.id).count() == 1


def test_payload_curto_cortado_em_palavra_e_com_nome():
    longo = "Hoje a Lua favorece conversas francas. " + "Palavra " * 40
    p = push_service.build_payload("Maria Souza", {"texto": {"clima": longo}})
    assert p["title"] == "Bom dia, Maria!" and p["body"] == "Hoje a Lua favorece conversas francas."
    sem_ponto = push_service.build_payload(None, {"texto": {"clima": "palavra " * 60}})
    assert len(sem_ponto["body"]) <= 140 and sem_ponto["body"].endswith("…") and sem_ponto["title"] == "Bom dia!"


def test_envio_diario_uma_vez_por_dia_e_remove_aparelho_morto(db):
    user, _ = make_user(db, "envio@example.com")
    db.add_all([
        PushSubscription(user_id=user.id, endpoint=SUB["endpoint"] + "-ok", p256dh="p" * 20, auth="a" * 16),
        PushSubscription(user_id=user.id, endpoint=SUB["endpoint"] + "-morto", p256dh="p" * 20, auth="a" * 16),
        PushSubscription(user_id=user.id, endpoint=SUB["endpoint"] + "-erro", p256dh="p" * 20, auth="a" * 16),
    ])
    db.commit()
    sent = []

    def fake_send(sub, payload):
        sent.append(sub["endpoint"])
        return "gone" if sub["endpoint"].endswith("morto") else "error" if sub["endpoint"].endswith("erro") else "ok"

    guidance = lambda d, uid, chart, day: {"texto": {"clima": "Dia bom para conversar."}}
    res = push_service.run_daily_push(db, date(2026, 10, 19), guidance, fake_send)
    assert res == {"sent": 1, "failed": 1, "removed": 1, "skipped": 0}
    assert db.query(PushSubscription).count() == 2  # o morto saiu

    sent.clear()
    again = push_service.run_daily_push(db, date(2026, 10, 19), guidance, fake_send)
    assert again["sent"] == 0 and sent == [SUB["endpoint"] + "-erro"]  # só reenvia a quem não recebeu hoje


def test_sem_mapa_nao_recebe(db):
    user, _ = make_user(db, "semmapa@example.com", chart=False)
    db.add(PushSubscription(user_id=user.id, endpoint=SUB["endpoint"] + "-sm", p256dh="p" * 20, auth="a" * 16))
    db.commit()
    res = push_service.run_daily_push(db, date(2026, 10, 19), lambda *a: {"texto": {"clima": "x"}}, lambda s, p: "ok")
    assert res["sent"] == 0 and res["skipped"] == 1
