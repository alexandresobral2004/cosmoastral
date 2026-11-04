"""Consistência do índice do RAG: arquivos de gerações diferentes não podem ser lidos como um índice só."""
import json
from pathlib import Path

import numpy as np
import pytest

from app.services import rag_service_fastembed as rag

DIM = 8
MODELO = "BAAI/bge-small-en-v1.5"


def _trecho(i):
    return {"text": f"trecho {i} de texto suficientemente longo para o índice.", "source": "A.md",
            "file_type": "markdown", "category": "astrology", "page": i,
            "metadata": {"source": "A.md", "file_type": "markdown", "category": "astrology"}}


def _gravar_indice(pasta: Path, quantidade: int) -> Path:
    documentos = [_trecho(i) for i in range(quantidade)]
    matriz = np.random.default_rng(2).standard_normal((quantidade, DIM)).astype(np.float32)
    rag.gravar_arquivos_indice(pasta, documentos, matriz, {"model_name": MODELO, "embedding_dim": DIM})
    return pasta


def test_indice_integro_carrega(tmp_path):
    pasta = _gravar_indice(tmp_path, 4)

    documentos, matriz, metadados = rag.ler_arquivos_indice(pasta, MODELO)

    assert len(documentos) == 4
    assert matriz.shape == (4, DIM)
    assert metadados["num_documents"] == 4


def test_metadados_de_outra_geracao_sao_rejeitados(tmp_path):
    # documents.json e embeddings.npy de uma geração com 3 documentos; metadata.json ainda de 4.
    pasta = _gravar_indice(tmp_path, 3)
    metadados = json.loads((pasta / "metadata.json").read_text(encoding="utf-8"))
    metadados["num_documents"] = 4
    (pasta / "metadata.json").write_text(json.dumps(metadados), encoding="utf-8")

    with pytest.raises(ValueError, match="inconsistente"):
        rag.ler_arquivos_indice(pasta, MODELO)
