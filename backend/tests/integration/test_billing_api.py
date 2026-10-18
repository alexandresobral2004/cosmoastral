"""Assinaturas: catálogo, checkout, cancelamento e webhook do Mercado Pago (sem chamar a rede)."""
import hashlib
import hmac
from decimal import Decimal

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import Subscription, User  # noqa: E402
from app.services import mercadopago_service as mp  # noqa: E402
from app.services.plans import PLANS, plan_of  # noqa: E402

SECRET = "segredo-de-teste"


@pytest.fixture()
def db(monkeypatch):
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(Subscription).delete()
    session.query(User).filter(User.email.like("%@cobranca.example.com")).delete(synchronize_session=False)
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "token-de-teste")
    monkeypatch.setattr(settings, "MP_WEBHOOK_SECRET", SECRET)
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def dias_atras(n):
    from datetime import datetime, timedelta, timezone
    return datetime.now(timezone.utc) - timedelta(days=n)


def make_user(db, nome="ana", **kw):
    user = User(email=f"{nome}@cobranca.example.com", name=nome, is_active=True, email_verified=True, **kw)
    db.add(user)
    db.commit()
    return user


def head(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


class FakeMP:
    """Substitui as chamadas ao Mercado Pago e guarda o que foi pedido."""
    def __init__(self, monkeypatch):
        self.created, self.cancelled, self.state = [], [], {}
        monkeypatch.setattr(mp, "create_subscription", self.create)
        monkeypatch.setattr(mp, "get_subscription", lambda pid: self.state[pid])
        monkeypatch.setattr(mp, "cancel_subscription", lambda pid: self.cancelled.append(pid) or {})

    def create(self, **kw):
        self.created.append(kw)
        return {"id": "pre-123", "status": "pending", "init_point": "https://mp.example/checkout/pre-123"}


def signed(data_id, request_id="req-1", ts="1700000000", secret=SECRET):
    manifesto = f"id:{data_id.lower()};request-id:{request_id};ts:{ts};"
    v1 = hmac.new(secret.encode(), manifesto.encode(), hashlib.sha256).hexdigest()
    return {"x-signature": f"ts={ts},v1={v1}", "x-request-id": request_id}


def aviso(c, data_id="pre-123", headers=None, topic="subscription_preapproval"):
    return c.post(f"/api/billing/webhook/mercadopago?data.id={data_id}&type={topic}",
                  json={"type": topic, "data": {"id": data_id}}, headers=headers if headers is not None else signed(data_id))


def test_planos_sao_publicos_e_trazem_precos_do_catalogo(db):
    body = TestClient(app).get("/api/billing/plans").json()
    assert [p["id"] for p in body["planos"]] == ["free", "essencial", "completo", "mestre"]
    assert {p["id"]: p["preco"] for p in body["planos"]} == {"free": 0, "essencial": 14.9, "completo": 29.9, "mestre": 59.9}
    assert body["pagamentos_ativos"] is True


def test_checkout_cobra_o_valor_do_catalogo_e_devolve_o_link(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db)
    r = TestClient(app).post("/api/billing/checkout", json={"plan": "completo"}, headers=head(user))

    assert r.status_code == 200 and r.json()["url"] == "https://mp.example/checkout/pre-123"
    assert fake.created[0]["amount"] == Decimal("29.90") and fake.created[0]["payer_email"] == user.email
    sub = db.query(Subscription).one()
    assert (sub.plan, sub.status, sub.mp_preapproval_id) == ("completo", "pending", "pre-123")
    assert fake.created[0]["external_reference"] == f"sub-{sub.id}"
    db.refresh(user)
    assert user.plan == "free"  # só o webhook libera o plano


def test_checkout_com_cartao_autoriza_e_libera_o_plano_sem_sair_do_site(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db)

    def autorizada(**kw):
        fake.created.append(kw)
        return {"id": "pre-123", "status": "authorized", "external_reference": kw["external_reference"],
                "auto_recurring": {"transaction_amount": float(kw["amount"])}}
    monkeypatch.setattr(mp, "create_subscription", autorizada)

    r = TestClient(app).post("/api/billing/checkout", json={"plan": "mestre", "card_token_id": "tok-1"}, headers=head(user))

    assert r.status_code == 200
    assert r.json()["url"] is None and r.json()["status"] == "authorized" and r.json()["plano"]["id"] == "mestre"
    assert fake.created[0]["card_token_id"] == "tok-1" and fake.created[0]["amount"] == Decimal("59.90")
    db.refresh(user)
    assert user.plan == "mestre"


def test_cartao_recusado_da_402_e_nao_deixa_assinatura(db, monkeypatch):
    user = make_user(db)

    def recusa(**kw):
        raise mp.MercadoPagoError("Mercado Pago recusou (400): cc_rejected")
    monkeypatch.setattr(mp, "create_subscription", recusa)

    r = TestClient(app).post("/api/billing/checkout", json={"plan": "completo", "card_token_id": "tok-ruim"}, headers=head(user))

    assert r.status_code == 402 and "cartão" in r.json()["detail"]
    assert db.query(Subscription).count() == 0


def test_checkout_recusa_plano_gratis_desconhecido_e_sem_login(db, monkeypatch):
    FakeMP(monkeypatch)
    user, c = make_user(db), TestClient(app)
    assert c.post("/api/billing/checkout", json={"plan": "free"}, headers=head(user)).status_code == 400
    assert c.post("/api/billing/checkout", json={"plan": "ouro"}, headers=head(user)).status_code == 400
    assert c.post("/api/billing/checkout", json={"plan": "mestre"}).status_code == 401


def test_checkout_sem_token_do_mercado_pago_da_503(db, monkeypatch):
    user = make_user(db)
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "")
    assert TestClient(app).post("/api/billing/checkout", json={"plan": "mestre"}, headers=head(user)).status_code == 503


def test_falha_do_mercado_pago_no_checkout_nao_deixa_assinatura_pendente(db, monkeypatch):
    user = make_user(db)

    def quebra(**kw):
        raise mp.MercadoPagoError("fora do ar")
    monkeypatch.setattr(mp, "create_subscription", quebra)

    assert TestClient(app).post("/api/billing/checkout", json={"plan": "mestre"}, headers=head(user)).status_code == 502
    assert db.query(Subscription).count() == 0


def test_webhook_authorized_libera_o_plano(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db)
    c = TestClient(app)
    c.post("/api/billing/checkout", json={"plan": "mestre"}, headers=head(user))
    fake.state["pre-123"] = {"id": "pre-123", "status": "authorized", "external_reference": f"sub-{db.query(Subscription).one().id}",
                             "auto_recurring": {"transaction_amount": 59.9}, "next_payment_date": "2026-11-18T10:00:00.000-03:00"}

    assert aviso(c).status_code == 200

    db.refresh(user)
    assert user.plan == "mestre" and plan_of(user).mensagens_chat_mes == 300
    me = c.get("/api/billing/me", headers=head(user)).json()
    assert me["assinatura"]["status"] == "authorized" and me["assinatura"]["proximo_pagamento"].startswith("2026-11-18")


def test_webhook_com_valor_diferente_do_plano_nao_libera(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db)
    c = TestClient(app)
    c.post("/api/billing/checkout", json={"plan": "mestre"}, headers=head(user))
    fake.state["pre-123"] = {"id": "pre-123", "status": "authorized", "auto_recurring": {"transaction_amount": 1.0}}

    assert aviso(c).status_code == 200
    db.refresh(user)
    assert user.plan == "free"


def test_webhook_cancelled_volta_ao_gratuito(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db, plan="completo")
    db.add(Subscription(user_id=user.id, plan="completo", status="authorized", amount=Decimal("29.90"),
                        payer_email=user.email, mp_preapproval_id="pre-9"))
    db.commit()
    fake.state["pre-9"] = {"id": "pre-9", "status": "cancelled", "auto_recurring": {"transaction_amount": 29.9}}

    assert aviso(TestClient(app), "pre-9").status_code == 200
    db.refresh(user)
    assert user.plan == "free"


def test_webhook_recusa_assinatura_errada_ou_ausente(db, monkeypatch):
    FakeMP(monkeypatch)
    c = TestClient(app)
    assert aviso(c, headers={}).status_code == 401
    assert aviso(c, headers=signed("pre-123", secret="outro-segredo")).status_code == 401
    assert aviso(c, data_id="pre-999", headers=signed("pre-123")).status_code == 401  # assinatura de outro id


def test_webhook_sem_segredo_configurado_recusa_tudo(db, monkeypatch):
    monkeypatch.setattr(settings, "MP_WEBHOOK_SECRET", "")
    assert aviso(TestClient(app)).status_code == 503


def test_webhook_de_outro_topico_so_confirma(db, monkeypatch):
    fake = FakeMP(monkeypatch)
    assert aviso(TestClient(app), topic="subscription_authorized_payment").json() == {"recebido": True}
    assert fake.state == {}


def test_webhook_com_falha_na_consulta_pede_nova_tentativa(db, monkeypatch):
    def quebra(pid):
        raise mp.MercadoPagoError("fora do ar")
    monkeypatch.setattr(mp, "get_subscription", quebra)
    assert aviso(TestClient(app)).status_code == 502


def test_cancelar_sem_data_de_proximo_pagamento_volta_ao_gratuito(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db, plan="essencial")
    db.add(Subscription(user_id=user.id, plan="essencial", status="authorized", amount=Decimal("14.90"),
                        payer_email=user.email, mp_preapproval_id="pre-7", authorized_at=dias_atras(10)))
    db.commit()
    c = TestClient(app)

    r = c.post("/api/billing/cancel", headers=head(user))

    assert r.status_code == 200 and fake.cancelled == ["pre-7"]
    db.refresh(user)
    assert user.plan == "free" and user.plan_until is None
    assert c.post("/api/billing/cancel", headers=head(user)).status_code == 404


def test_cancelar_mantem_o_plano_ate_o_proximo_pagamento_e_depois_expira(db, monkeypatch):
    from datetime import datetime, timedelta, timezone
    fake, user = FakeMP(monkeypatch), make_user(db, plan="mestre")
    fim = datetime.now(timezone.utc) + timedelta(days=20)
    db.add(Subscription(user_id=user.id, plan="mestre", status="authorized", amount=Decimal("59.90"),
                        payer_email=user.email, mp_preapproval_id="pre-8", next_payment_date=fim, authorized_at=dias_atras(10)))
    db.commit()
    c = TestClient(app)

    me = c.post("/api/billing/cancel", headers=head(user)).json()

    assert me["plano"]["id"] == "mestre"  # pagou o mês: segue com o Mestre
    db.refresh(user)
    assert user.plan == "mestre" and user.plan_until is not None
    assert c.get("/api/billing/me", headers=head(user)).json()["acesso_ate"].startswith(fim.date().isoformat())
    user.plan_until = datetime.now(timezone.utc) - timedelta(seconds=1)  # o prazo passou
    db.commit()
    assert c.get("/api/billing/me", headers=head(user)).json()["plano"]["id"] == "free"


def test_quem_ja_assina_nao_abre_outro_checkout(db, monkeypatch):
    FakeMP(monkeypatch)
    user = make_user(db)
    db.add(Subscription(user_id=user.id, plan="essencial", status="authorized", amount=Decimal("14.90"),
                        payer_email=user.email, mp_preapproval_id="pre-7"))
    db.commit()
    assert TestClient(app).post("/api/billing/checkout", json={"plan": "mestre"}, headers=head(user)).status_code == 409


def test_premium_do_admin_vale_completo_e_admin_vale_mestre(db):
    assert plan_of(make_user(db, "p", is_premium=True)).id == "completo"
    assert plan_of(make_user(db, "a", is_admin=True)).id == "mestre"
    assert plan_of(make_user(db, "g")).id == "free"
    assert PLANS["mestre"].mensagens_chat_mes == 300


def test_assinatura_do_mercado_pago_confere_hmac_conhecido():
    manifesto = "id:abc;request-id:r1;ts:10;"
    v1 = hmac.new(b"s", manifesto.encode(), hashlib.sha256).hexdigest()
    assert mp.verify_signature(x_signature=f"ts=10,v1={v1}", x_request_id="r1", data_id="ABC", secret="s") is True
    assert mp.verify_signature(x_signature=f"ts=11,v1={v1}", x_request_id="r1", data_id="abc", secret="s") is False
    assert mp.verify_signature(x_signature="lixo", x_request_id="r1", data_id="abc", secret="s") is False


def test_cancelar_nos_7_dias_encerra_o_acesso_e_marca_reembolso(db, monkeypatch):
    from datetime import datetime, timedelta, timezone
    fake, user = FakeMP(monkeypatch), make_user(db, plan="mestre")
    db.add(Subscription(user_id=user.id, plan="mestre", status="authorized", amount=Decimal("59.90"), payer_email=user.email,
                        mp_preapproval_id="pre-5", authorized_at=dias_atras(3),
                        next_payment_date=datetime.now(timezone.utc) + timedelta(days=27)))
    db.commit()

    r = TestClient(app).post("/api/billing/cancel", headers=head(user)).json()

    assert r["reembolso"] is True and r["plano"]["id"] == "free"
    db.refresh(user)
    assert user.plan == "free" and user.plan_until is None
    assert db.query(Subscription).one().refund_due is True


def test_cancelar_depois_dos_7_dias_nao_marca_reembolso(db, monkeypatch):
    from datetime import datetime, timedelta, timezone
    fake, user = FakeMP(monkeypatch), make_user(db, plan="mestre")
    db.add(Subscription(user_id=user.id, plan="mestre", status="authorized", amount=Decimal("59.90"), payer_email=user.email,
                        mp_preapproval_id="pre-6", authorized_at=dias_atras(8),
                        next_payment_date=datetime.now(timezone.utc) + timedelta(days=22)))
    db.commit()

    r = TestClient(app).post("/api/billing/cancel", headers=head(user)).json()

    assert r["reembolso"] is False and r["plano"]["id"] == "mestre"
    assert db.query(Subscription).one().refund_due is False


def test_cotas_valem_30_por_cento_nos_primeiros_7_dias(db):
    from app.services.plans import quota_for
    mestre = PLANS["mestre"]
    assert quota_for(mestre, dias_atras(2)) == {"geracoes_ia_mes": 30, "mensagens_chat_mes": 90}
    assert quota_for(mestre, dias_atras(8)) == {"geracoes_ia_mes": 100, "mensagens_chat_mes": 300}
    assert quota_for(PLANS["free"], dias_atras(1))["geracoes_ia_mes"] == 3  # gratuito não tem arrependimento


def test_webhook_authorized_registra_o_inicio_dos_7_dias(db, monkeypatch):
    fake, user = FakeMP(monkeypatch), make_user(db)
    c = TestClient(app)
    c.post("/api/billing/checkout", json={"plan": "essencial"}, headers=head(user))
    fake.state["pre-123"] = {"id": "pre-123", "status": "authorized", "auto_recurring": {"transaction_amount": 14.9}}
    aviso(c)
    assert db.query(Subscription).one().authorized_at is not None
    assert c.get("/api/billing/me", headers=head(user)).json()["limites"] == {"geracoes_ia_mes": 9, "mensagens_chat_mes": 0, "geracoes_ia_usadas": 0}


@pytest.mark.parametrize("tipo", ["subscription_preapproval", "subscription", "preapproval"])
def test_webhook_aceita_os_nomes_do_aviso_da_assinatura(db, monkeypatch, tipo):
    fake, user = FakeMP(monkeypatch), make_user(db)
    c = TestClient(app)
    c.post("/api/billing/checkout", json={"plan": "essencial"}, headers=head(user))
    fake.state["pre-123"] = {"id": "pre-123", "status": "authorized", "auto_recurring": {"transaction_amount": 14.9}}

    assert aviso(c, topic=tipo).status_code == 200

    db.refresh(user)
    assert user.plan == "essencial"



# --- Diagnóstico: onde está o "pagamento indisponível" ---

def test_planos_mostram_pagamento_desligado_e_logam_o_motivo(db, monkeypatch, caplog):
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "")
    with caplog.at_level("WARNING"):
        body = TestClient(app).get("/api/billing/plans").json()

    assert body["pagamentos_ativos"] is False
    assert "DESLIGADO" in caplog.text and "MP_ACCESS_TOKEN vazio" in caplog.text


def test_token_so_com_espacos_conta_como_desligado(db, monkeypatch):
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "  \n")
    assert TestClient(app).get("/api/billing/plans").json()["pagamentos_ativos"] is False


def test_checkout_sem_token_responde_503_e_loga_plano_e_usuario(db, monkeypatch, caplog):
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "")
    user = make_user(db)
    with caplog.at_level("WARNING"):
        r = TestClient(app).post("/api/billing/checkout", json={"plan": "completo"}, headers=head(user))

    assert r.status_code == 503
    assert f"usuário {user.id}" in caplog.text and "plano completo" in caplog.text


@pytest.mark.parametrize("token, esperado", [
    ('"APP_USR-123-abc"', "aspas"),
    ("APP_USR-123-abc \n", "espaço ou quebra de linha"),
    ("abc123", "formato inesperado"),
])
def test_diagnostico_aponta_erro_de_digitacao_no_token_sem_expor_o_valor(db, monkeypatch, token, esperado):
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", token)
    info = mp.diagnose()

    assert any(esperado in problema for problema in info["problems"])
    assert token.strip() not in str(info)


def test_diagnostico_sem_segredo_do_webhook_avisa(db, monkeypatch):
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "APP_USR-123-abc")
    monkeypatch.setattr(settings, "MP_WEBHOOK_SECRET", "")
    info = mp.diagnose()

    assert info["enabled"] is True and info["webhook_secret_set"] is False
    assert any("MP_WEBHOOK_SECRET" in problema for problema in info["problems"])


def test_endpoint_de_diagnostico_e_so_de_administrador(db, monkeypatch):
    monkeypatch.setattr(settings, "MP_ACCESS_TOKEN", "APP_USR-123-abc")
    comum, admin = make_user(db, "comum"), make_user(db, "chefe", is_admin=True)

    assert TestClient(app).get("/api/billing/diagnostico", headers=head(comum)).status_code == 403
    r = TestClient(app).get("/api/billing/diagnostico", headers=head(admin))
    assert r.status_code == 200 and r.json()["enabled"] is True and r.json()["token_kind"] == "APP_USR"
    assert "APP_USR-123-abc" not in r.text
