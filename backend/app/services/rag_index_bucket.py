"""Baixa o índice do RAG do bucket S3 (Railway) para o diretório local, se estiver faltando ou desatualizado.

Sem as variáveis RAG_INDEX_* definidas (dev local), não faz nada.
"""
import json
import logging
import os
from pathlib import Path

logger = logging.getLogger(__name__)

ARQUIVOS_DO_INDICE = ("documents.json", "embeddings.npy", "metadata.json")
PREFIXO_NO_BUCKET = "rag_index_fastembed/"
# ETag de cada arquivo na última baixada; tamanho igual não prova que o conteúdo é o mesmo.
MARCADOR_ETAGS = ".bucket_etags.json"
_VARIAVEIS_OBRIGATORIAS = (
    "RAG_INDEX_BUCKET",
    "RAG_INDEX_ENDPOINT",
    "RAG_INDEX_ACCESS_KEY_ID",
    "RAG_INDEX_SECRET_ACCESS_KEY",
)


class RagIndexBucketError(RuntimeError):
    """Falha ao obter o índice do bucket. A mensagem nunca contém credenciais."""


def _config_do_bucket():
    """Devolve a config do bucket, ou None se as variáveis não estiverem todas definidas."""
    valores = {nome: os.environ.get(nome, "").strip() for nome in _VARIAVEIS_OBRIGATORIAS}
    faltando = [nome for nome, valor in valores.items() if not valor]
    if len(faltando) == len(_VARIAVEIS_OBRIGATORIAS):
        return None
    if faltando:
        # Só os nomes das variáveis, nunca os valores.
        logger.warning("Bucket do índice RAG ignorado: variáveis ausentes: %s", ", ".join(faltando))
        return None
    return {
        "bucket": valores["RAG_INDEX_BUCKET"],
        "endpoint": valores["RAG_INDEX_ENDPOINT"],
        "access_key": valores["RAG_INDEX_ACCESS_KEY_ID"],
        "secret_key": valores["RAG_INDEX_SECRET_ACCESS_KEY"],
        "region": os.environ.get("RAG_INDEX_REGION", "").strip() or "auto",
    }


def _etags_locais(pasta: Path) -> dict:
    """ETags gravados na última baixada. Marcador ausente ou ilegível vira vazio (baixa de novo)."""
    try:
        dados = json.loads((pasta / MARCADOR_ETAGS).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return dados if isinstance(dados, dict) else {}


def ensure_index_local(index_dir: str) -> None:
    """Garante os arquivos do índice em index_dir, baixando do bucket se faltarem ou se o conteúdo remoto mudou."""
    config = _config_do_bucket()
    if config is None:
        return

    try:
        import boto3
    except ImportError:
        raise RagIndexBucketError("boto3 não instalado: não é possível baixar o índice do bucket") from None

    pasta = Path(index_dir)
    cliente = boto3.client(
        "s3",
        endpoint_url=config["endpoint"],
        region_name=config["region"],
        aws_access_key_id=config["access_key"],
        aws_secret_access_key=config["secret_key"],
    )
    bucket = config["bucket"]

    chave_atual = None
    try:
        remotos = {}
        for nome in ARQUIVOS_DO_INDICE:
            chave_atual = PREFIXO_NO_BUCKET + nome
            cabecalho = cliente.head_object(Bucket=bucket, Key=chave_atual)
            remotos[nome] = (cabecalho["ContentLength"], cabecalho.get("ETag"))

        etags_locais = _etags_locais(pasta)
        precisa_baixar = any(
            not (pasta / nome).exists()
            or (pasta / nome).stat().st_size != tamanho
            # ETag ausente no remoto não prova nada: baixa por segurança.
            or etag is None
            or etags_locais.get(nome) != etag
            for nome, (tamanho, etag) in remotos.items()
        )
        if not precisa_baixar:
            return

        pasta.mkdir(parents=True, exist_ok=True)
        temporarios = {}
        try:
            # Baixa tudo para temporários primeiro; só troca os nomes finais quando os três chegaram.
            for nome in ARQUIVOS_DO_INDICE:
                chave_atual = PREFIXO_NO_BUCKET + nome
                temporario = pasta / (nome + ".download")
                cliente.download_file(bucket, chave_atual, str(temporario))
                temporarios[nome] = temporario
            for nome in ARQUIVOS_DO_INDICE:
                os.replace(temporarios[nome], pasta / nome)
            # Marcador por último: se cair antes, a próxima execução só baixa de novo.
            marcador_tmp = pasta / (MARCADOR_ETAGS + ".tmp")
            marcador_tmp.write_text(json.dumps({nome: etag for nome, (_, etag) in remotos.items()}), encoding="utf-8")
            os.replace(marcador_tmp, pasta / MARCADOR_ETAGS)
        finally:
            for temporario in temporarios.values():
                if temporario.exists():
                    temporario.unlink()
    except RagIndexBucketError:
        raise
    except Exception as e:
        # Log e erro levam só o tipo da exceção e a chave, nunca credenciais nem a mensagem original.
        logger.error("Falha ao obter o índice do RAG do bucket (chave %s, erro %s)", chave_atual, type(e).__name__)
        raise RagIndexBucketError(
            f"não foi possível obter o índice do RAG do bucket (erro {type(e).__name__})"
        ) from None
