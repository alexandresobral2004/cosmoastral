"""CRUD de usuários na administração: só admin entra; editar, tornar admin/premium, desativar e excluir."""
import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from datetime import datetime, timezone  # noqa: E402

from app.api.auth import record_login  # noqa: E402
from app.models.database import AiUsage, BirthChart, ChatUsage, User  # noqa: E402
from app.services.chat_service import month_period  # noqa: E402

BOSS = "chefe.admin@example.com"


@pytest.fixture()
def db(monkeypatch):
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(BirthChart).delete()
    session.query(AiUsage).delete()
    session.query(ChatUsage).delete()
    session.query(User).filter(User.email.like("%@usuarios.example.com")).delete(synchronize_session=False)
    session.query(User).filter(User.email == BOSS).delete()
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    monkeypatch.setattr(settings, "ADMIN_EMAILS", BOSS)
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def make(db, email, **kw):
    user = User(email=email, name=kw.pop("name", "Pessoa"), is_active=True, email_verified=True, **kw)
    db.add(user)
    db.commit()
    return user


def head(user):
    return {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


def test_so_admin_acessa_e_sem_login_e_401(db):
    boss, comum = make(db, BOSS), make(db, "comum@usuarios.example.com")
    c = TestClient(app)
    assert c.get("/api/admin/users").status_code == 401
    assert c.get("/api/admin/users", headers=head(comum)).status_code == 403
    assert c.patch(f"/api/admin/users/{comum.id}", json={"is_admin": True}, headers=head(comum)).status_code == 403
    assert c.delete(f"/api/admin/users/{boss.id}", headers=head(comum)).status_code == 403
    assert c.get("/api/admin/users", headers=head(boss)).status_code == 200


def test_lista_busca_filtra_e_nao_vaza_senha(db):
    boss = make(db, BOSS)
    make(db, "ana@usuarios.example.com", name="Ana Lima", is_premium=True)
    make(db, "bia@usuarios.example.com", name="Bia Souza")
    c, h = TestClient(app), head(boss)
    body = c.get("/api/admin/users?search=ana", headers=h).json()
    assert [u["email"] for u in body["users"]] == ["ana@usuarios.example.com"] and body["total"] == 1
    assert "password_hash" not in body["users"][0] and "verification_code" not in body["users"][0]
    assert [u["email"] for u in c.get("/api/admin/users?filter=premium", headers=h).json()["users"]] == ["ana@usuarios.example.com"]
    assert c.get("/api/admin/users?filter=admin", headers=h).json()["users"][0]["email"] == BOSS
    assert c.get("/api/admin/users?page_size=1&page=2", headers=h).json()["page"] == 2


def test_torna_admin_e_premium_e_o_novo_admin_passa_a_ter_acesso(db):
    boss, comum = make(db, BOSS), make(db, "novo@usuarios.example.com")
    c = TestClient(app)
    assert c.get("/api/admin/status", headers=head(comum)).json() == {"is_admin": False}
    r = c.patch(f"/api/admin/users/{comum.id}", json={"is_admin": True, "is_premium": True, "name": "  Novo Nome "}, headers=head(boss))
    assert r.status_code == 200 and r.json()["is_admin"] and r.json()["is_premium"] and r.json()["name"] == "Novo Nome"
    assert r.json()["admin_fixed"] is False
    assert c.get("/api/admin/status", headers=head(comum)).json() == {"is_admin": True}
    assert c.get("/api/admin/users", headers=head(comum)).status_code == 200
    # e pode ser rebaixado de novo
    assert c.patch(f"/api/admin/users/{comum.id}", json={"is_admin": False}, headers=head(boss)).json()["is_admin"] is False
    assert c.get("/api/admin/users", headers=head(comum)).status_code == 403


def test_protecoes_admin_fixo_e_a_si_mesmo(db):
    boss, outro = make(db, BOSS), make(db, "outro@usuarios.example.com", is_admin=True)
    c, h = TestClient(app), head(boss)
    assert c.patch(f"/api/admin/users/{boss.id}", json={"is_admin": False}, headers=h).status_code == 400
    assert c.patch(f"/api/admin/users/{boss.id}", json={"is_active": False}, headers=h).status_code == 400
    assert c.delete(f"/api/admin/users/{boss.id}", headers=h).status_code == 400
    # um admin comum não rebaixa nem exclui o admin fixo
    assert c.patch(f"/api/admin/users/{boss.id}", json={"is_admin": False}, headers=head(outro)).status_code == 400
    assert c.delete(f"/api/admin/users/{boss.id}", headers=head(outro)).status_code == 400
    # nem se rebaixa
    assert c.patch(f"/api/admin/users/{outro.id}", json={"is_admin": False}, headers=head(outro)).status_code == 400


def test_edita_email_sem_duplicar_nem_tomar_o_do_admin_fixo(db):
    boss, a, b = make(db, BOSS), make(db, "a@usuarios.example.com"), make(db, "b@usuarios.example.com")
    c, h = TestClient(app), head(boss)
    assert c.patch(f"/api/admin/users/{a.id}", json={"email": "B@usuarios.example.com"}, headers=h).status_code == 400
    assert c.patch(f"/api/admin/users/{a.id}", json={"email": BOSS.upper()}, headers=h).status_code == 400
    assert c.patch(f"/api/admin/users/{a.id}", json={"email": "invalido"}, headers=h).status_code == 422
    assert c.patch(f"/api/admin/users/{a.id}", json={"email": "novo-a@usuarios.example.com"}, headers=h).json()["email"] == "novo-a@usuarios.example.com"
    assert c.patch("/api/admin/users/99999999", json={"name": "x"}, headers=h).status_code == 404


def test_desativar_e_excluir_apagam_os_dados_ligados(db):
    from datetime import datetime
    boss, alvo = make(db, BOSS), make(db, "alvo@usuarios.example.com")
    db.add(BirthChart(user_id=alvo.id, name="Alvo", birth_date=datetime(1990, 1, 1), birth_time="10:00", birth_place="X",
                      latitude=0.0, longitude=0.0, sun_sign="Capricórnio", moon_sign="Touro", ascendant_sign="Leão"))
    db.commit()
    c, h = TestClient(app), head(boss)
    assert c.patch(f"/api/admin/users/{alvo.id}", json={"is_active": False}, headers=h).json()["is_active"] is False
    assert c.delete(f"/api/admin/users/{alvo.id}", headers=h).json() == {"deleted": alvo.id}
    assert db.query(User).filter_by(email="alvo@usuarios.example.com").first() is None
    assert db.query(BirthChart).filter_by(name="Alvo").count() == 0
    assert c.delete(f"/api/admin/users/{alvo.id}", headers=h).status_code == 404


def test_trocar_o_proprio_email_nao_da_acesso_de_admin(db):
    boss, comum = make(db, BOSS), make(db, "comum@usuarios.example.com")
    r = TestClient(app).put("/api/auth/me", json={"email": BOSS.upper()}, headers=head(comum))
    assert r.status_code == 400


def test_lista_mostra_consumo_e_ultimo_login(db):
    boss = make(db, BOSS)
    ana = make(db, "ana@usuarios.example.com", name="Ana Lima", plan="essencial")
    db.add_all([AiUsage(user_id=ana.id, period=month_period(), used=4), AiUsage(user_id=ana.id, period="2020-01", used=10),
                ChatUsage(user_id=ana.id, period=month_period(), used=2)])
    db.commit()
    record_login(db, ana)

    rows = {u["email"]: u for u in TestClient(app).get("/api/admin/users", headers=head(boss)).json()["users"]}

    assert rows["ana@usuarios.example.com"]["ia_mes"] == 4 and rows["ana@usuarios.example.com"]["ia_total"] == 14
    assert rows["ana@usuarios.example.com"]["chat_mes"] == 2
    assert rows["ana@usuarios.example.com"]["ia_limite"] == 30 and rows["ana@usuarios.example.com"]["plan"] == "essencial"
    assert datetime.fromisoformat(rows["ana@usuarios.example.com"]["last_login_at"]).year == datetime.now(timezone.utc).year
    assert rows[BOSS]["last_login_at"] is None and rows[BOSS]["ia_mes"] == 0


def test_login_registra_data_e_hora(db):
    from app.api.auth import hash_password

    ana = make(db, "ana@usuarios.example.com", password_hash=hash_password("Senha@1234"))
    assert ana.last_login_at is None
    response = TestClient(app).post("/api/auth/login", json={"email": ana.email, "password": "Senha@1234"})
    assert response.status_code == 200
    db.refresh(ana)
    assert ana.last_login_at is not None


def test_admin_fixo_usa_o_plano_mestre(db):
    boss = make(db, BOSS)
    row = TestClient(app).get("/api/admin/users?search=chefe", headers=head(boss)).json()["users"][0]
    assert row["plan"] == "mestre" and row["chat_limite"] > 0


def test_admin_libera_plano_acima_da_assinatura_e_ele_continua_valendo_mesmo_sem_assinatura_paga(db):
    from app.api.billing import recompute_user_plan
    boss = make(db, BOSS)
    cliente = make(db, "assinante@usuarios.example.com", plan="essencial")
    c, h = TestClient(app), head(boss)
    r = c.patch(f"/api/admin/users/{cliente.id}", json={"plan_granted": "mestre"}, headers=h)
    assert r.status_code == 200
    assert r.json()["plan"] == "mestre" and r.json()["plan_paid"] == "essencial" and r.json()["plan_granted"] == "mestre"
    # cancelou a assinatura, cartão falhou etc.: o plano liberado pelo admin continua valendo
    db.refresh(cliente)
    recompute_user_plan(db, cliente)
    db.commit()
    row = c.get("/api/admin/users?search=assinante", headers=h).json()["users"][0]
    assert row["plan"] == "mestre" and row["plan_paid"] == "free" and row["plan_granted"] == "mestre"
    # "free" tira o plano liberado; plano desconhecido é recusado
    assert c.patch(f"/api/admin/users/{cliente.id}", json={"plan_granted": "free"}, headers=h).json()["plan_granted"] is None
    assert c.patch(f"/api/admin/users/{cliente.id}", json={"plan_granted": "ouro"}, headers=h).status_code == 400
    # quem não é admin não libera plano
    assert c.patch(f"/api/admin/users/{cliente.id}", json={"plan_granted": "mestre"}, headers=head(cliente)).status_code == 403


def test_admin_libera_plano_pra_quem_nunca_assinou_nada(db):
    """Quem está no Gratuito puro (nunca pagou) também pode ser promovido pelo admin."""
    boss = make(db, BOSS)
    gratuito = make(db, "gratuito@usuarios.example.com", plan="free")
    c, h = TestClient(app), head(boss)
    r = c.patch(f"/api/admin/users/{gratuito.id}", json={"plan_granted": "mestre"}, headers=h)
    assert r.status_code == 200
    assert r.json()["plan"] == "mestre" and r.json()["plan_paid"] == "free" and r.json()["plan_granted"] == "mestre"


def test_excluir_cancela_a_assinatura_no_mercado_pago_antes_de_apagar(db, monkeypatch):
    from app.models.database import Subscription
    from app.services import mercadopago_service as mp
    cancelados = []
    monkeypatch.setattr(mp, "cancel_subscription", lambda pid: cancelados.append(pid) or {})
    boss, alvo = make(db, BOSS), make(db, "pagante@usuarios.example.com")
    db.add(Subscription(user_id=alvo.id, plan="essencial", status="authorized", amount=29.9,
                        payer_email="pagante@usuarios.example.com", mp_preapproval_id="pre-9"))
    db.commit()
    assert TestClient(app).delete(f"/api/admin/users/{alvo.id}", headers=head(boss)).status_code == 200
    assert cancelados == ["pre-9"]


def test_excluir_nao_apaga_a_conta_se_o_mercado_pago_nao_cancelar(db, monkeypatch):
    from app.models.database import Subscription
    from app.services import mercadopago_service as mp
    def falha(pid):
        raise mp.MercadoPagoError("fora do ar")
    monkeypatch.setattr(mp, "cancel_subscription", falha)
    boss, alvo = make(db, BOSS), make(db, "pagante2@usuarios.example.com")
    db.add(Subscription(user_id=alvo.id, plan="essencial", status="authorized", amount=29.9,
                        payer_email="pagante2@usuarios.example.com", mp_preapproval_id="pre-10"))
    db.commit()
    resp = TestClient(app).delete(f"/api/admin/users/{alvo.id}", headers=head(boss))
    assert resp.status_code == 502
    assert db.query(User).filter_by(email="pagante2@usuarios.example.com").first() is not None
