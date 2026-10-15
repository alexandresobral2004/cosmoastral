"""Provedor OpenAI e escolha do provedor por configuração (sem chamar a rede)."""
from types import SimpleNamespace

import pytest

from app.core.config import settings
from app.services.ai_provider_service import OpenAIProvider, _resolve_provider


class FakeCompletions:
    def __init__(self, fail_first_with=None):
        self.calls = []
        self.fail_first_with = fail_first_with

    def create(self, **params):
        self.calls.append(params)
        if self.fail_first_with and len(self.calls) == 1:
            raise Exception(self.fail_first_with)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="texto da IA"))])


def provider_com(completions, model="gpt-4o-mini", monkeypatch=None):
    monkeypatch.setattr(settings, "OPENAI_MODEL", model)
    p = OpenAIProvider()
    p.client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    return p


@pytest.mark.unit
def test_usa_max_completion_tokens_e_o_modelo_configurado(monkeypatch):
    comp = FakeCompletions()
    p = provider_com(comp, "gpt-4o-mini", monkeypatch)

    assert p.generate_text("sistema", "usuário", temperature=0.5, max_tokens=1234) == "texto da IA"

    params = comp.calls[0]
    assert params["model"] == "gpt-4o-mini"
    assert params["max_completion_tokens"] == 1234 and "max_tokens" not in params
    assert params["temperature"] == 0.5 and "top_p" in params


@pytest.mark.unit
@pytest.mark.parametrize("modelo", ["gpt-5", "gpt-5-mini", "o3-mini", "o1"])
def test_modelos_de_raciocinio_nao_recebem_parametros_de_amostragem(monkeypatch, modelo):
    comp = FakeCompletions()
    provider_com(comp, modelo, monkeypatch).generate_text("s", "u")

    params = comp.calls[0]
    assert not {"temperature", "top_p", "frequency_penalty", "presence_penalty"} & set(params)


@pytest.mark.unit
def test_repete_sem_amostragem_quando_o_modelo_recusa_o_parametro(monkeypatch):
    comp = FakeCompletions(fail_first_with="Unsupported value: 'temperature' does not support 0.7")
    p = provider_com(comp, "gpt-4o-mini", monkeypatch)

    assert p.generate_text("s", "u") == "texto da IA"
    assert len(comp.calls) == 2 and "temperature" not in comp.calls[1]


@pytest.mark.unit
def test_outros_erros_nao_sao_engolidos(monkeypatch):
    comp = FakeCompletions(fail_first_with="Incorrect API key provided")
    p = provider_com(comp, "gpt-4o-mini", monkeypatch)

    with pytest.raises(Exception, match="Incorrect API key"):
        p.generate_text("s", "u")
    assert len(comp.calls) == 1


@pytest.mark.unit
def test_sem_chave_o_provedor_fica_indisponivel(monkeypatch):
    monkeypatch.setattr(settings, "OPENAI_API_KEY", "")
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    assert OpenAIProvider().is_available() is False


class TestEscolhaDoProvedor:
    @pytest.fixture(autouse=True)
    def _chaves(self, monkeypatch):
        for nome in ("GROQ_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_API_KEY", "ANTHROPIC_API_KEY", "GEMINI_API_KEY"):
            monkeypatch.setattr(settings, nome, "")
            monkeypatch.delenv(nome, raising=False)

    @pytest.mark.unit
    def test_ai_provider_openai_escolhe_openai(self, monkeypatch):
        monkeypatch.setattr(settings, "AI_PROVIDER", "openai")
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-teste")
        monkeypatch.setattr(settings, "GROQ_API_KEY", "gsk-teste")

        assert _resolve_provider().get_provider_name() == "openai"

    @pytest.mark.unit
    def test_sem_a_chave_preferida_cai_para_outro_provedor(self, monkeypatch):
        monkeypatch.setattr(settings, "AI_PROVIDER", "groq")
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-teste")

        assert _resolve_provider().get_provider_name() == "openai"

    @pytest.mark.unit
    def test_sem_nenhuma_chave_nao_ha_provedor(self, monkeypatch):
        monkeypatch.setattr(settings, "AI_PROVIDER", "openai")
        assert _resolve_provider() is None

    @pytest.mark.unit
    def test_modelo_entra_na_chave_do_cache(self, monkeypatch):
        from app.services.ai_cache import CachedAIProvider
        monkeypatch.setattr(settings, "OPENAI_API_KEY", "sk-teste")
        monkeypatch.setattr(settings, "OPENAI_MODEL", "modelo-a")

        class Loja:
            chaves = []
            def get(self, key, max_age): Loja.chaves.append(key); return "cache"
            def set(self, *a): pass

        from datetime import timedelta
        ca = CachedAIProvider(OpenAIProvider(), Loja(), timedelta(days=1)); ca.generate_text("s", "u")
        monkeypatch.setattr(settings, "OPENAI_MODEL", "modelo-b")
        cb = CachedAIProvider(OpenAIProvider(), Loja(), timedelta(days=1)); cb.generate_text("s", "u")

        assert Loja.chaves[0] != Loja.chaves[1]
