"""Registro de tokens por chamada de IA: grava no banco, estima o custo e mostra ao administrador."""
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import AiCall, User  # noqa: E402
from app.services import ai_tokens  # noqa: E402
from app.services.ai_provider_service import OpenAIProvider  # noqa: E402

DOMAIN = "@tokens.example.com"


@pytest.fixture()
def db(monkeypatch):
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(AiCall).delete()
    session.query(User).filter(User.email.like(f"%{DOMAIN}")).delete(synchronize_session=False)
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    monkeypatch.setattr(settings, "AI_USD_BRL", 5.0)
    ai_tokens.set_scope(None, "outro")
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def make_user(db, nome, **kw):
    user = User(email=f"{nome}{DOMAIN}", name=nome, is_active=True, email_verified=True, **kw)
    db.add(user)
    db.commit()
    return user, {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


def usage(prompt=1000, completion=500, reasoning=0):
    return SimpleNamespace(prompt_tokens=prompt, completion_tokens=completion,
                           completion_tokens_details=SimpleNamespace(reasoning_tokens=reasoning))


def provider_com_usage(monkeypatch, u):
    monkeypatch.setattr(settings, "OPENAI_FALLBACK_MODEL", "")
    p = OpenAIProvider()
    resposta = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="texto"))], usage=u)
    p.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kw: resposta)))
    return p


def test_chamada_da_openai_grava_modelo_tokens_usuario_e_rota(db, monkeypatch):
    user, _ = make_user(db, "ana")
    ai_tokens.set_scope(user.id, "/api/numerology/interpretation")
    monkeypatch.setattr(settings, "OPENAI_MODEL", "gpt-4o-mini")

    provider_com_usage(monkeypatch, usage(1200, 400, 100)).generate_text("s", "u")

    row = db.query(AiCall).one()
    assert (row.user_id, row.feature, row.model) == (user.id, "/api/numerology/interpretation", "gpt-4o-mini")
    assert (row.prompt_tokens, row.completion_tokens, row.reasoning_tokens) == (1200, 400, 100)
    assert row.duration_ms >= 0


def test_resposta_sem_usage_nao_grava_nem_quebra(db, monkeypatch, caplog):
    with caplog.at_level("WARNING"):
        assert provider_com_usage(monkeypatch, None).generate_text("s", "u") == "texto"
    assert db.query(AiCall).count() == 0 and "sem 'usage'" in caplog.text


def test_falha_ao_gravar_nao_derruba_a_geracao(db, monkeypatch, caplog):
    import app.core.database as database

    def quebrado():
        raise RuntimeError("banco fora do ar")
    monkeypatch.setattr(database, "SessionLocal", quebrado)

    with caplog.at_level("ERROR"):
        assert provider_com_usage(monkeypatch, usage()).generate_text("s", "u") == "texto"
    assert "falha ao gravar" in caplog.text


def test_custo_usa_a_tabela_de_precos_e_o_cambio():
    # 1000 de entrada a US$ 0,15/M + 500 de saída a US$ 0,60/M = US$ 0,00045 -> R$ 0,00225 com câmbio 5
    settings.AI_USD_BRL, antes = 5.0, settings.AI_USD_BRL
    try:
        assert ai_tokens.cost_brl("gpt-4o-mini", 1000, 500) == 0.0022
        assert ai_tokens.cost_brl("modelo-sem-preco", 1000, 500) is None
    finally:
        settings.AI_USD_BRL = antes


def test_resumo_soma_por_rota_e_modelo_e_marca_custo_incompleto(db):
    for feature, model, p, c in (("chat", "gpt-4o-mini", 1_000_000, 0), ("chat", "gpt-4o-mini", 0, 1_000_000),
                                 ("/api/solar-return/interpretation", "gpt-5.6-luna", 500, 500)):
        db.add(AiCall(user_id=None, feature=feature, model=model, prompt_tokens=p, completion_tokens=c))
    db.commit()

    resumo = ai_tokens.summary(db, 30)

    assert resumo["por_rota"]["chat"]["chamadas"] == 2 and resumo["por_rota"]["chat"]["custo_brl"] == 3.75  # (0,15+0,60) x 5
    assert resumo["por_rota"]["chat"]["custo_incompleto"] is False
    assert resumo["por_modelo"]["gpt-5.6-luna"]["custo_incompleto"] is True
    assert resumo["total"]["chamadas"] == 3 and resumo["total"]["custo_incompleto"] is True


def test_resumo_ignora_chamadas_fora_do_periodo(db):
    from datetime import datetime, timedelta, timezone
    db.add(AiCall(feature="chat", model="gpt-4o-mini", prompt_tokens=10, completion_tokens=10,
                  created_at=datetime.now(timezone.utc) - timedelta(days=60)))
    db.commit()
    assert ai_tokens.summary(db, 30)["total"]["chamadas"] == 0


def test_endpoint_so_para_administrador(db):
    comum, h_comum = make_user(db, "comum", is_premium=True)
    _, h_admin = make_user(db, "chefe", is_admin=True)
    db.add(AiCall(feature="chat", model="gpt-4o-mini", prompt_tokens=100, completion_tokens=50))
    db.commit()
    c = TestClient(app)

    assert c.get("/api/admin/ai-usage", headers=h_comum).status_code == 403
    assert c.get("/api/admin/ai-usage").status_code == 401
    r = c.get("/api/admin/ai-usage?days=7", headers=h_admin)
    assert r.status_code == 200 and r.json()["dias"] == 7 and r.json()["total"]["chamadas"] == 1


def test_abrir_o_ticket_define_usuario_e_rota_das_chamadas_seguintes(db):
    from app.services import ai_access

    user, _ = make_user(db, "premium", is_premium=True)
    ai_access.open_ticket(db, user, "/api/solar-return/interpretation")
    ai_tokens.record("gpt-4o-mini", usage(300, 100), 12)

    row = db.query(AiCall).one()
    assert (row.user_id, row.feature, row.prompt_tokens) == (user.id, "/api/solar-return/interpretation", 300)


def test_dependencia_llm_access_passa_o_caminho_da_requisicao(db, monkeypatch):
    """A rota real abre o ticket com request.url.path; confere pelo que chega ao open_ticket."""
    from app.services import ai_access

    vistos = []
    original = ai_access.open_ticket
    monkeypatch.setattr(ai_access, "open_ticket", lambda d, u, feature="outro": (vistos.append(feature), original(d, u, feature))[1])
    _, head = make_user(db, "vip", is_premium=True)

    TestClient(app).post("/api/numerology/interpretation", json={}, headers=head)

    assert vistos == ["/api/numerology/interpretation"]


def test_preco_de_modelo_novo_vem_da_configuracao(monkeypatch):
    monkeypatch.setattr(settings, "AI_PRICES_USD_PER_M", '{"gpt-5.6-luna": [2, 8]}')
    monkeypatch.setattr(settings, "AI_USD_BRL", 5.0)
    # 1M de entrada a US$ 2 + 1M de saída a US$ 8 = US$ 10 -> R$ 50
    assert ai_tokens.cost_brl("gpt-5.6-luna", 1_000_000, 1_000_000) == 50.0
    assert ai_tokens.cost_brl("gpt-4o-mini", 1_000_000, 0) == 0.75  # a tabela do código continua valendo


def test_configuracao_de_precos_invalida_cai_na_tabela_do_codigo(monkeypatch, caplog):
    monkeypatch.setattr(settings, "AI_PRICES_USD_PER_M", "isso não é json")
    with caplog.at_level("ERROR"):
        assert ai_tokens.cost_brl("gpt-5.6-luna", 100, 100) is None
        assert ai_tokens.cost_brl("gpt-4o-mini", 1_000_000, 0) is not None
    assert "inválida" in caplog.text
