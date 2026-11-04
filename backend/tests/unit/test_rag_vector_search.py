"""Busca vetorizada do RAG: o top-k tem que ser o mesmo do laço Python anterior (cosseno por documento)."""
import hashlib
import json

import numpy as np
import pytest

from app.services import rag_service_fastembed as rag

DIM = 16


def _vetor_do_texto(texto: str) -> np.ndarray:
    """Embedding falso e determinístico, não normalizado de propósito (a busca tem que normalizar)."""
    semente = int(hashlib.sha256(texto.encode("utf-8")).hexdigest()[:8], 16)
    return np.random.default_rng(semente).standard_normal(DIM)


class FakeTextEmbedding:
    def __init__(self, model_name=None, **kwargs):
        self.model_name = model_name

    def embed(self, texts, batch_size=None, **kwargs):
        for texto in texts:
            yield _vetor_do_texto(texto)


@pytest.fixture()
def criar_servico(monkeypatch, tmp_path):
    monkeypatch.setattr(rag, "HAS_FASTEMBED", True)
    monkeypatch.setattr(rag, "TextEmbedding", FakeTextEmbedding)

    def criar():
        return rag.RAGServiceFastEmbed(
            docs_path=str(tmp_path / "docs"),
            index_path=str(tmp_path / "indice"),
            groq_api_key=None,
            bge_model_name="BAAI/bge-small-en-v1.5",
        )

    return criar


def _corpus(n=300):
    categorias = ["astrology", "numerology", "saude"]
    documentos = [
        {
            "text": f"trecho {i} sobre o tema {i % 17} da obra {i % 5}, com texto suficiente para o teste",
            "source": f"Livro {i % 5}",
            "file_type": "pdf",
            "category": categorias[i % 3],
            "page": i,
            "metadata": {"source": f"Livro {i % 5}", "pagina_pdf": i + 1},
        }
        for i in range(n)
    ]
    return documentos


def _aprendidos(n=40):
    categorias = ["astrology", "numerology"]
    return [
        {
            "text": f"Interpretação aprendida número {i} sobre o tema {i % 7}, com detalhes suficientes para passar do limite.",
            "metadata": {"origem": "aprendizado"},
            "category": categorias[i % 2],
        }
        for i in range(n)
    ]


def _cosseno(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def _laco_anterior(documentos, aprendidos, consulta, top_k, categoria):
    """Reproduz o laço Python que existia antes da vetorização: cosseno por documento, boost de 5% nos aprendidos."""
    pontos = []
    for doc in documentos:
        if categoria and doc["category"] != categoria:
            continue
        pontos.append((_cosseno(consulta, _vetor_do_texto(doc["text"])), doc["text"]))
    for doc in aprendidos:
        if categoria and doc["category"] != categoria:
            continue
        pontos.append((_cosseno(consulta, _vetor_do_texto(doc["text"])) * 1.05, doc["text"]))
    pontos.sort(key=lambda p: p[0], reverse=True)
    return [texto for _, texto in pontos[:top_k]]


def _servico_com_indice(criar_servico, documentos, aprendidos=()):
    gravador = criar_servico()
    gravador.documents = [dict(d) for d in documentos]
    gravador.embeddings_matrix = np.array([_vetor_do_texto(d["text"]) for d in documentos])
    gravador.save_index(index_version="2026-11-03-teste")
    servico = criar_servico()
    assert servico.load_index()
    servico.add_learned_documents([(a["text"], a["metadata"], a["category"]) for a in aprendidos])
    return servico


@pytest.mark.parametrize("categoria", [None, "astrology", "numerology", "saude"])
@pytest.mark.parametrize("top_k", [1, 5, 9])
def test_top_k_igual_ao_laco_anterior(criar_servico, monkeypatch, categoria, top_k):
    documentos, aprendidos = _corpus(), _aprendidos()
    servico = _servico_com_indice(criar_servico, documentos, aprendidos)
    servico.embedding_model = FakeTextEmbedding()
    for i in range(12):
        consulta_texto = f"pergunta de teste número {i} sobre mapa e signos"
        monkeypatch.setattr(servico.embedding_model, "embed",
                            lambda textos, batch_size=None, t=consulta_texto, **kw: iter([_vetor_do_texto(t)]))

        obtido = [r["text"] for r in servico.search(consulta_texto, top_k=top_k, category=categoria)]
        esperado = _laco_anterior(documentos, aprendidos, _vetor_do_texto(consulta_texto), top_k, categoria)

        assert obtido == esperado


def test_carregamento_nao_cria_lista_python_por_trecho(criar_servico):
    documentos = _corpus(50)
    servico = _servico_com_indice(criar_servico, documentos)

    assert all("embedding" not in doc for doc in servico.documents)
    assert servico.embeddings_matrix.dtype == np.float32
    assert servico.embeddings_matrix.shape == (50, DIM)
    normas = np.linalg.norm(servico.embeddings_matrix, axis=1)
    assert np.allclose(normas, 1.0, atol=1e-5)


def test_indice_com_contagens_divergentes_nao_carrega(criar_servico, tmp_path):
    documentos = _corpus(10)
    servico = _servico_com_indice(criar_servico, documentos)
    assert servico.load_index()

    arquivo = tmp_path / "indice" / "documents.json"
    arquivo.write_text(json.dumps(documentos[:6], ensure_ascii=False), encoding="utf-8")

    assert criar_servico().load_index() is False


def test_trechos_aprendidos_entram_na_busca_vetorizada(criar_servico, monkeypatch):
    aprendidos = _aprendidos(8)

    class FakeAprendizado:
        def get_learned_interpretations(self, category=None, limit=None):
            return [{"text": a["text"], "metadata": a["metadata"], "category": a["category"]} for a in aprendidos]

    monkeypatch.setattr("app.services.rag_learning_service.get_learning_service", lambda: FakeAprendizado())
    servico = _servico_com_indice(criar_servico, _corpus(20))
    servico.load_learned_documents()

    assert servico.learned_embeddings_matrix.shape == (8, DIM)
    alvo = aprendidos[3]["text"]
    melhor = servico.search(alvo, top_k=1)[0]
    assert melhor["text"] == alvo
    assert melhor["is_learned"] is True


def test_save_index_grava_versao_e_contagem_por_fonte(criar_servico, tmp_path):
    documentos = _corpus(30)
    _servico_com_indice(criar_servico, documentos)

    metadados = json.loads((tmp_path / "indice" / "metadata.json").read_text(encoding="utf-8"))

    assert metadados["index_version"] == "2026-11-03-teste"
    assert metadados["num_documents"] == 30
    assert metadados["chunks_por_fonte"] == {"Livro 0": 6, "Livro 1": 6, "Livro 2": 6, "Livro 3": 6, "Livro 4": 6}


def _laco_de_referencia_top_k(escores, k):
    """Referência independente: ordena por escore decrescente e, em empate, pelo menor índice."""
    pares = sorted(range(len(escores)), key=lambda i: (-escores[i], i))
    return pares[:k]


@pytest.mark.parametrize("semente", [0, 1, 2])
@pytest.mark.parametrize("k", [1, 7, 50])
def test_top_k_com_empates_na_fronteira_igual_ao_laco_anterior(semente, k):
    # Escores com poucos valores distintos: muitos empates, inclusive exatamente na fronteira do k.
    escores = np.random.default_rng(semente).integers(0, 4, size=1000).astype(np.float64) / 4.0

    obtido = rag._top_k_posicoes(escores, k)

    assert obtido.tolist() == _laco_de_referencia_top_k(escores.tolist(), k)
