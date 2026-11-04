"""/health informa rag_docs e index_version sem carregar o modelo: se o serviço não existe, não é criado."""
import json

from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app
from app.services import rag_service_fastembed as rag


class FakeServicoRag:
    documents = [{"text": "a"}, {"text": "b"}, {"text": "c"}]
    index_version = "2026-11-03-abc123"


def test_health_com_servico_carregado_responde_do_singleton(monkeypatch):
    monkeypatch.setattr(rag, "_rag_service_instance", FakeServicoRag())

    r = TestClient(app).get("/health")

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["status"] == "healthy"
    assert corpo["rag_docs"] == 3
    assert corpo["index_version"] == "2026-11-03-abc123"
    assert corpo["rag_carregado"] is True


def test_health_sem_servico_le_metadados_do_indice_e_nao_cria_singleton(monkeypatch, tmp_path):
    monkeypatch.setattr(rag, "_rag_service_instance", None)
    monkeypatch.setattr(settings, "INDEX_PATH", str(tmp_path))
    (tmp_path / "metadata.json").write_text(
        json.dumps({"num_documents": 42, "index_version": "2026-11-03-teste"}), encoding="utf-8")

    def nao_deve_ser_chamado():
        raise AssertionError("/health não pode carregar o serviço RAG")

    monkeypatch.setattr(rag, "get_rag_service", nao_deve_ser_chamado)

    r = TestClient(app).get("/health")

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["status"] == "healthy"
    assert corpo["rag_docs"] == 42
    assert corpo["index_version"] == "2026-11-03-teste"
    assert corpo["rag_carregado"] is False
    assert rag._rag_service_instance is None


def test_health_sem_servico_e_sem_indice_no_disco_mostra_zero(monkeypatch, tmp_path):
    monkeypatch.setattr(rag, "_rag_service_instance", None)
    monkeypatch.setattr(settings, "INDEX_PATH", str(tmp_path / "nao_existe"))

    r = TestClient(app).get("/health")

    assert r.status_code == 200
    corpo = r.json()
    assert corpo["rag_docs"] == 0
    assert corpo["index_version"] is None
    assert corpo["rag_carregado"] is False
    assert rag._rag_service_instance is None
