"""Planetas, regente e sinastria ficam salvos no banco: reabrir não gasta IA nem cota; atualizar gera de novo (sem rede)."""
from types import SimpleNamespace

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import AiUsage, User, UserInterpretation  # noqa: E402
from app.services import ai_provider_service  # noqa: E402
from app.services.ai_provider_service import AIProviderService  # noqa: E402
from app.services.chat_service import month_period  # noqa: E402

DOMAIN = "@salvos.example.com"
client = TestClient(app)

PLANETA = {"planet": "Vênus", "sign": "Touro", "house": 2}
REGENTE = {"ascendant": "Aquário", "ruler": "Urano", "rulerSign": "Escorpião", "rulerHouse": 3}
SINASTRIA = {"sign1": "Leão", "sign2": "Áries", "language": "pt"}


class FakeAI(AIProviderService):
    """Conta quantas vezes foi chamado e devolve um texto numerado."""
    chamadas = 0

    def generate_text(self, system_prompt, user_prompt, temperature=0.7, max_tokens=2000, **kwargs):
        type(self).chamadas += 1
        return f"texto {type(self).chamadas}"

    def is_available(self): return True
    def get_provider_name(self): return "falso"

    @property
    def model_name(self): return "falso-1"


@pytest.fixture()
def db(monkeypatch):
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    session.query(AiUsage).delete()
    session.query(UserInterpretation).delete()
    session.query(User).filter(User.email.like(f"%{DOMAIN}")).delete(synchronize_session=False)
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    FakeAI.chamadas = 0
    from app.api import dependencies
    dependencies._llm_limiter._hits.clear()  # o limite por minuto é em memória e os ids de usuário se repetem entre testes
    usados = []
    monkeypatch.setattr(ai_provider_service, "get_ai_provider",
                        lambda *a, use_cache=True, **k: (usados.append(use_cache), FakeAI())[1])
    # sinastria: sem RAG de verdade
    from app.services import rag_service_fastembed
    from app.services.synastry import context as synastry_context
    monkeypatch.setattr(rag_service_fastembed, "get_rag_service", lambda: object())
    monkeypatch.setattr(synastry_context, "build_synastry_context",
                        lambda *a, **k: SimpleNamespace(full_context="ctx", sign1_raw="s1", sign2_raw="s2"))
    session.cache_usados = usados
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def make_user(db, nome, **kw):
    user = User(email=f"{nome}{DOMAIN}", name=nome, is_active=True, email_verified=True, **kw)
    db.add(user)
    db.commit()
    return user, {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


ROTAS = [
    ("/api/interpretation/planet", PLANETA),
    ("/api/interpretation/chart-ruler", REGENTE),
    ("/api/synastry/interpretation", SINASTRIA),
]


@pytest.mark.parametrize("path, corpo", ROTAS)
def test_primeira_vez_gera_e_salva_e_a_segunda_vem_do_banco(db, path, corpo):
    user, head = make_user(db, "ana", plan="completo")

    primeira = client.post(path, json=corpo, headers=head).json()
    segunda = client.post(path, json=corpo, headers=head).json()

    assert primeira["interpretation"] == "texto 1" and primeira["saved"] is True
    assert segunda["interpretation"] == "texto 1" and segunda["saved"] is True and segunda["updated_at"]
    assert FakeAI.chamadas == 1  # a segunda leitura não chamou a IA
    assert db.query(UserInterpretation).filter_by(user_id=user.id).count() == 1


@pytest.mark.parametrize("path, corpo", ROTAS)
def test_atualizar_gera_de_novo_sem_cache_e_troca_o_texto_salvo(db, path, corpo):
    user, head = make_user(db, "bia", plan="completo")
    client.post(path, json=corpo, headers=head)

    nova = client.post(path, json={**corpo, "regenerate": True}, headers=head).json()

    assert nova["interpretation"] == "texto 2"
    assert client.post(path, json=corpo, headers=head).json()["interpretation"] == "texto 2"
    assert db.query(UserInterpretation).filter_by(user_id=user.id).count() == 1
    assert False in db.cache_usados  # a atualização pediu o provedor sem cache


@pytest.mark.parametrize("path, corpo", ROTAS)
def test_cada_usuario_tem_o_seu_texto(db, path, corpo):
    _, head_a = make_user(db, "um", plan="completo")
    _, head_b = make_user(db, "dois", plan="completo")
    client.post(path, json=corpo, headers=head_a)
    segundo = client.post(path, json=corpo, headers=head_b).json()
    assert segundo["interpretation"] == "texto 2" and FakeAI.chamadas == 2


@pytest.mark.parametrize("path, corpo", ROTAS)
def test_sem_cota_ainda_le_o_salvo_mas_nao_gera_nem_atualiza(db, path, corpo):
    user, head = make_user(db, "cota", plan="completo")
    client.post(path, json=corpo, headers=head)
    db.add(AiUsage(user_id=user.id, period=month_period(), used=100))  # estourou as 100 do plano
    db.commit()

    assert client.post(path, json=corpo, headers=head).json()["interpretation"] == "texto 1"  # salvo: sem custo
    bloqueado = client.post(path, json={**corpo, "regenerate": True}, headers=head)
    assert bloqueado.status_code == 402 and "interpretações do mês" in bloqueado.json()["detail"]
    assert FakeAI.chamadas == 1


def test_planetas_diferentes_ficam_em_linhas_diferentes(db):
    user, head = make_user(db, "multi", plan="essencial")
    client.post("/api/interpretation/planet", json=PLANETA, headers=head)
    client.post("/api/interpretation/planet", json={"planet": "Marte", "sign": "Áries", "house": 1}, headers=head)
    assert {r.kind for r in db.query(UserInterpretation).filter_by(user_id=user.id)} == {"planet_Vênus", "planet_Marte"}


def test_mudar_o_signo_do_planeta_invalida_o_texto_salvo(db):
    _, head = make_user(db, "mudou", plan="essencial")
    client.post("/api/interpretation/planet", json=PLANETA, headers=head)
    novo = client.post("/api/interpretation/planet", json={**PLANETA, "sign": "Gêmeos"}, headers=head).json()
    assert novo["interpretation"] == "texto 2"


def test_pares_diferentes_de_signos_na_sinastria_sao_salvos_separados(db):
    user, head = make_user(db, "casal", plan="completo")
    client.post("/api/synastry/interpretation", json=SINASTRIA, headers=head)
    client.post("/api/synastry/interpretation", json={**SINASTRIA, "sign2": "Libra"}, headers=head)
    assert db.query(UserInterpretation).filter_by(user_id=user.id).count() == 2


def test_sinastria_continua_exigindo_o_plano_completo(db):
    _, head = make_user(db, "ess", plan="essencial")
    assert client.post("/api/synastry/interpretation", json=SINASTRIA, headers=head).status_code == 402
    assert FakeAI.chamadas == 0
