"""Sincronização do índice com o manifesto (backend/rag_sources.yaml): remove, mantém inativos, idempotente."""
import importlib.util
from pathlib import Path

import numpy as np
import pytest

from app.services import rag_service_fastembed as rag

DIM = 8
SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "add_book_to_index.py"


@pytest.fixture(scope="module")
def script():
    spec = importlib.util.spec_from_file_location("add_book_to_index", SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


def _trecho(fonte, i, categoria="astrology"):
    return {
        "text": f"{fonte} trecho {i}, texto de teste suficientemente longo para o índice do RAG.",
        "source": fonte,
        "file_type": "markdown",
        "category": categoria,
        "page": i,
        "metadata": {"source": fonte, "file_type": "markdown", "category": categoria},
    }


def _gravar_indice_inicial(pasta: Path):
    documentos = [_trecho("Ativo.md", 1), _trecho("Ativo.md", 2), _trecho("Inativo.pdf", 1, "numerology"),
                  _trecho("Interno.md", 1)]
    rng = np.random.default_rng(1)
    matriz = rng.standard_normal((len(documentos), DIM)).astype(np.float32)
    rag.gravar_arquivos_indice(pasta, documentos, matriz, {
        "model_name": "BAAI/bge-small-en-v1.5", "embedding_dim": DIM, "num_documents": len(documentos),
        "index_version": "inicial",
    })
    return pasta


def _obra(id_, fonte, ativo=True, categoria="astrology", arquivo="arquivo.pdf", deslocamento=0,
          idioma="pt", licenca="proprio"):
    return {"id": id_, "fonte": fonte, "arquivo": arquivo, "categoria": categoria, "idioma": idioma,
            "deslocamento": deslocamento, "licenca": licenca, "ativo": ativo}


def test_manifesto_rejeita_categoria_desconhecida(script):
    with pytest.raises(script.ManifestoInvalido):
        script.validar_manifesto({"obras": [_obra("a", "A.md", categoria="tarot")]})


def test_manifesto_rejeita_fonte_repetida(script):
    with pytest.raises(script.ManifestoInvalido):
        script.validar_manifesto({"obras": [_obra("a", "A.md"), _obra("b", "A.md")]})


def test_sync_remove_fora_do_manifesto_e_mantem_inativos(script, tmp_path):
    pasta = _gravar_indice_inicial(tmp_path / "indice")
    obras = script.validar_manifesto({"obras": [
        _obra("ativo", "Ativo.md", licenca="proprio"),
        _obra("inativo", "Inativo.pdf", ativo=False, categoria="numerology", licenca="uso_interno"),
    ]})

    script.sincronizar(pasta, obras, pasta_livros=tmp_path, manifesto_sha256="abc")

    documentos, matriz, metadados = rag.ler_arquivos_indice(pasta, "BAAI/bge-small-en-v1.5")
    fontes = {d["source"] for d in documentos}
    assert fontes == {"Ativo.md", "Inativo.pdf"}
    assert matriz.shape[0] == len(documentos)
    inativo = next(d for d in documentos if d["source"] == "Inativo.pdf")
    assert inativo["metadata"]["ativo"] is False
    ativo = next(d for d in documentos if d["source"] == "Ativo.md")
    assert ativo["metadata"]["fonte_id"] == "ativo"
    assert ativo["metadata"]["licenca"] == "proprio"
    assert ativo["metadata"]["idioma"] == "pt"
    assert ativo["metadata"]["pagina_pdf"] is None
    assert metadados["chunks_por_fonte"] == {"Ativo.md": 2, "Inativo.pdf": 1}
    assert metadados["manifesto_sha256"] == "abc"


def test_sync_e_idempotente(script, tmp_path):
    pasta = _gravar_indice_inicial(tmp_path / "indice")
    obras = script.validar_manifesto({"obras": [_obra("ativo", "Ativo.md"),
                                                _obra("inativo", "Inativo.pdf", ativo=False)]})
    script.sincronizar(pasta, obras, pasta_livros=tmp_path, manifesto_sha256="abc")
    primeira = (pasta / "documents.json").read_bytes()

    mudancas = script.sincronizar(pasta, obras, pasta_livros=tmp_path, manifesto_sha256="abc")

    assert mudancas == 0
    assert (pasta / "documents.json").read_bytes() == primeira


def test_obra_nova_sem_arquivo_nao_altera_o_indice(script, tmp_path):
    pasta = _gravar_indice_inicial(tmp_path / "indice")
    antes = (pasta / "documents.json").read_bytes()
    obras = script.validar_manifesto({"obras": [_obra("novo", "Novo.pdf", arquivo="nao_existe.pdf")]})

    with pytest.raises(script.ArquivoAusente):
        script.sincronizar(pasta, obras, pasta_livros=tmp_path, manifesto_sha256="abc")

    assert (pasta / "documents.json").read_bytes() == antes
