"""Acesso pago à IA: plano mínimo, cota mensal e gasto só quando a IA é chamada de verdade."""
import pytest
from fastapi import HTTPException

from app.services import ai_access
from app.services.ai_provider_service import AIProviderService
from app.services.plans import at_least


class FakeProvider(AIProviderService):
    def __init__(self):
        self.calls = 0

    def generate_text(self, system_prompt, user_prompt, temperature=0.7, max_tokens=2000, **kwargs):
        self.calls += 1
        return "texto"

    def is_available(self):
        return True

    def get_provider_name(self):
        return "fake"


@pytest.fixture
def charged(monkeypatch):
    gastos = []
    monkeypatch.setattr(ai_access, "_charge", lambda user_id: gastos.append(user_id))
    return gastos


@pytest.mark.unit
def test_ordem_dos_planos():
    assert at_least("mestre", "completo")
    assert at_least("completo", "completo")
    assert not at_least("essencial", "completo")
    assert not at_least("free", "essencial")


@pytest.mark.unit
def test_gasta_uma_geracao_por_requisicao(charged):
    ai_access._ticket.set(ai_access.Ticket(user_id=7, plan_name="Gratuito", limit=3, used=0))
    provider = ai_access.MeteredProvider(FakeProvider())

    provider.generate_text("s", "u")
    provider.generate_text("s", "u")  # a mesma requisição chamando a IA de novo não gasta outra

    assert charged == [7]


@pytest.mark.unit
def test_sem_ticket_nao_gasta(charged):
    ai_access._ticket.set(None)
    ai_access.MeteredProvider(FakeProvider()).generate_text("s", "u")
    assert charged == []


@pytest.mark.unit
def test_cota_esgotada_devolve_402():
    ai_access._ticket.set(ai_access.Ticket(user_id=7, plan_name="Gratuito", limit=3, used=3))
    with pytest.raises(HTTPException) as erro:
        ai_access.ensure_generation()
    assert erro.value.status_code == 402
    assert "Gratuito" in erro.value.detail


@pytest.mark.unit
def test_cota_com_saldo_passa():
    ai_access._ticket.set(ai_access.Ticket(user_id=7, plan_name="Gratuito", limit=3, used=2))
    ai_access.ensure_generation()
