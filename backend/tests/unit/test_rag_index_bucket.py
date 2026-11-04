"""Download do índice RAG a partir do bucket S3, com cliente falso (sem rede)."""
import sys
import types

import pytest

from app.services import rag_index_bucket as mod

ARQUIVOS = ("documents.json", "embeddings.npy", "metadata.json")
SEGREDO = "segredo-super-secreto-123"
VARIAVEIS = {
    "RAG_INDEX_BUCKET": "bucket-teste",
    "RAG_INDEX_ENDPOINT": "https://s3.exemplo.invalid",
    "RAG_INDEX_ACCESS_KEY_ID": "chave-publica-teste",
    "RAG_INDEX_SECRET_ACCESS_KEY": SEGREDO,
}


class FakeS3:
    """Cliente falso: guarda objetos em memória e registra as chamadas."""

    def __init__(self, objetos, falhar_em=None):
        self.objetos = objetos
        self.etags = {chave: f'"etag-{chave}-v1"' for chave in objetos}
        self.falhar_em = falhar_em
        self.baixados = []

    def head_object(self, Bucket, Key):
        return {"ContentLength": len(self.objetos[Key]), "ETag": self.etags[Key]}

    def download_file(self, Bucket, Key, Filename):
        if self.falhar_em == Key:
            raise ConnectionError(f"falha simulada ao baixar {Key}")
        with open(Filename, "wb") as f:
            f.write(self.objetos[Key])
        self.baixados.append(Key)


@pytest.fixture
def objetos_bucket():
    return {f"rag_index_fastembed/{nome}": f"conteudo novo de {nome}".encode() for nome in ARQUIVOS}


@pytest.fixture
def config_bucket(monkeypatch):
    for nome, valor in VARIAVEIS.items():
        monkeypatch.setenv(nome, valor)
    monkeypatch.delenv("RAG_INDEX_REGION", raising=False)


def _instalar_s3(monkeypatch, fake):
    modulo = types.ModuleType("boto3")
    modulo.client = lambda *args, **kwargs: fake
    monkeypatch.setitem(sys.modules, "boto3", modulo)


def test_sem_variaveis_do_bucket_nao_baixa_nada(monkeypatch, tmp_path, objetos_bucket):
    for nome in VARIAVEIS:
        monkeypatch.delenv(nome, raising=False)
    fake = FakeS3(objetos_bucket)
    _instalar_s3(monkeypatch, fake)

    mod.ensure_index_local(str(tmp_path))

    assert fake.baixados == []
    assert list(tmp_path.iterdir()) == []


def test_arquivos_faltando_baixa_os_tres_na_ordem(monkeypatch, tmp_path, config_bucket, objetos_bucket):
    fake = FakeS3(objetos_bucket)
    _instalar_s3(monkeypatch, fake)

    mod.ensure_index_local(str(tmp_path))

    assert fake.baixados == [f"rag_index_fastembed/{nome}" for nome in ARQUIVOS]
    for nome in ARQUIVOS:
        assert (tmp_path / nome).read_bytes() == objetos_bucket[f"rag_index_fastembed/{nome}"]


def test_segunda_execucao_sem_mudanca_no_bucket_nao_baixa(monkeypatch, tmp_path, config_bucket, objetos_bucket):
    fake = FakeS3(objetos_bucket)
    _instalar_s3(monkeypatch, fake)
    mod.ensure_index_local(str(tmp_path))
    fake.baixados.clear()

    mod.ensure_index_local(str(tmp_path))

    assert fake.baixados == []


def test_trocado_no_bucket_com_mesmo_tamanho_baixa_de_novo(monkeypatch, tmp_path, config_bucket, objetos_bucket):
    fake = FakeS3(objetos_bucket)
    _instalar_s3(monkeypatch, fake)
    mod.ensure_index_local(str(tmp_path))
    fake.baixados.clear()

    # Mesmo tamanho, conteúdo diferente: só o ETag muda.
    for chave, conteudo in objetos_bucket.items():
        fake.objetos[chave] = bytes(b ^ 0x01 for b in conteudo)
        fake.etags[chave] = f'"etag-{chave}-v2"'

    mod.ensure_index_local(str(tmp_path))

    assert fake.baixados == [f"rag_index_fastembed/{nome}" for nome in ARQUIVOS]
    for nome in ARQUIVOS:
        assert (tmp_path / nome).read_bytes() == fake.objetos[f"rag_index_fastembed/{nome}"]


def test_tamanho_diferente_baixa_de_novo(monkeypatch, tmp_path, config_bucket, objetos_bucket):
    for nome in ARQUIVOS:
        (tmp_path / nome).write_bytes(b"antigo")
    fake = FakeS3(objetos_bucket)
    _instalar_s3(monkeypatch, fake)

    mod.ensure_index_local(str(tmp_path))

    assert fake.baixados == [f"rag_index_fastembed/{nome}" for nome in ARQUIVOS]
    assert (tmp_path / "metadata.json").read_bytes() == objetos_bucket["rag_index_fastembed/metadata.json"]


def test_erro_do_bucket_levanta_sem_vazar_segredo(monkeypatch, tmp_path, config_bucket, objetos_bucket, caplog):
    class FakeComErro(FakeS3):
        def head_object(self, Bucket, Key):
            raise PermissionError(f"acesso negado com a chave {SEGREDO}")

    _instalar_s3(monkeypatch, FakeComErro(objetos_bucket))
    caplog.set_level("DEBUG")

    with pytest.raises(mod.RagIndexBucketError) as info:
        mod.ensure_index_local(str(tmp_path))

    assert SEGREDO not in str(info.value)
    assert SEGREDO not in caplog.text


def test_falha_de_download_nao_mexe_nos_arquivos_antigos(monkeypatch, tmp_path, config_bucket, objetos_bucket):
    antigos = {nome: f"antigo {nome}".encode() for nome in ARQUIVOS}
    for nome, conteudo in antigos.items():
        (tmp_path / nome).write_bytes(conteudo)
    fake = FakeS3(objetos_bucket, falhar_em="rag_index_fastembed/embeddings.npy")
    _instalar_s3(monkeypatch, fake)

    with pytest.raises(mod.RagIndexBucketError):
        mod.ensure_index_local(str(tmp_path))

    for nome, conteudo in antigos.items():
        assert (tmp_path / nome).read_bytes() == conteudo
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(ARQUIVOS)


def test_falha_de_download_nao_marca_como_atualizado(monkeypatch, tmp_path, config_bucket, objetos_bucket):
    fake = FakeS3(objetos_bucket, falhar_em="rag_index_fastembed/embeddings.npy")
    _instalar_s3(monkeypatch, fake)
    with pytest.raises(mod.RagIndexBucketError):
        mod.ensure_index_local(str(tmp_path))

    fake.falhar_em = None
    fake.baixados.clear()
    mod.ensure_index_local(str(tmp_path))

    assert fake.baixados == [f"rag_index_fastembed/{nome}" for nome in ARQUIVOS]
