#!/usr/bin/env python3
"""Mantém o índice RAG em sincronia com o manifesto backend/rag_sources.yaml, ou acrescenta um livro (PDF).

Uso (dentro do backend):
    python scripts/add_book_to_index.py --manifesto rag_sources.yaml          # confere e mostra o plano, não grava
    python scripts/add_book_to_index.py --manifesto rag_sources.yaml --sync   # aplica, obra por obra
    python scripts/add_book_to_index.py <pdf> --fonte "Autor - Título" --idioma en --licenca licenciado
        [--categoria astrology|numerology|saude] [--deslocamento N]           # acrescenta um livro só

--sync remove do índice as fontes que não estão no manifesto, troca as que mudaram e acrescenta as ativas
que faltam. Obras com ativo: false ficam no índice (só marcadas). Sem arquivo de livro, nada é gravado.
"""
import argparse
import hashlib
import sys
from datetime import date
from pathlib import Path

import numpy as np
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.rag_service_fastembed import (  # noqa: E402
    RAGServiceFastEmbed,
    _chunk_text,
    _embed_em_lotes,
    _normalizar,
    gravar_arquivos_indice,
    ler_arquivos_indice,
)

try:
    from pypdf import PdfReader
except ImportError:  # PyPDF2 é o que a imagem do backend traz
    from PyPDF2 import PdfReader

BACKEND = Path(__file__).resolve().parents[1]
INDICE_PADRAO = BACKEND / "rag_index_fastembed"
MANIFESTO_PADRAO = BACKEND / "rag_sources.yaml"
LIVROS_PADRAO = BACKEND.parent / "docs" / "livros"

CATEGORIAS = ("astrology", "numerology", "saude")
IDIOMAS = ("pt", "en")
LICENCAS = ("proprio", "dominio_publico", "licenciado", "uso_interno")
CAMPOS_OBRA = ("id", "fonte", "arquivo", "categoria", "idioma", "deslocamento", "licenca", "ativo")
CAMPOS_DO_TRECHO = ("fonte_id", "idioma", "licenca", "ativo", "deslocamento", "arquivo")


class ManifestoInvalido(ValueError):
    pass


class ArquivoAusente(FileNotFoundError):
    pass


def validar_manifesto(bruto) -> list:
    """Confere o manifesto na entrada. Devolve a lista de obras ou levanta ManifestoInvalido."""
    obras = bruto.get("obras") if isinstance(bruto, dict) else None
    if not isinstance(obras, list) or not obras:
        raise ManifestoInvalido("o manifesto precisa de uma lista 'obras' não vazia")
    ids, fontes = set(), set()
    for n, obra in enumerate(obras, 1):
        if not isinstance(obra, dict):
            raise ManifestoInvalido(f"obra {n}: não é um mapeamento")
        faltam = [c for c in CAMPOS_OBRA if c not in obra]
        sobram = [c for c in obra if c not in CAMPOS_OBRA]
        if faltam or sobram:
            raise ManifestoInvalido(f"obra {n}: campos faltando {faltam} ou desconhecidos {sobram}")
        for campo in ("id", "fonte", "arquivo"):
            if not isinstance(obra[campo], str) or not obra[campo].strip():
                raise ManifestoInvalido(f"obra {n}: '{campo}' precisa ser texto não vazio")
        if obra["categoria"] not in CATEGORIAS:
            raise ManifestoInvalido(f"obra {n}: categoria '{obra['categoria']}' inválida (use {CATEGORIAS})")
        if obra["idioma"] not in IDIOMAS:
            raise ManifestoInvalido(f"obra {n}: idioma '{obra['idioma']}' inválido (use {IDIOMAS})")
        if obra["licenca"] not in LICENCAS:
            raise ManifestoInvalido(f"obra {n}: licenca '{obra['licenca']}' inválida (use {LICENCAS})")
        desl = obra["deslocamento"]
        if not isinstance(desl, int) or isinstance(desl, bool) or desl < 0:
            raise ManifestoInvalido(f"obra {n}: deslocamento precisa ser inteiro >= 0")
        if not isinstance(obra["ativo"], bool):
            raise ManifestoInvalido(f"obra {n}: ativo precisa ser true ou false")
        if obra["id"] in ids or obra["fonte"] in fontes:
            raise ManifestoInvalido(f"obra {n}: id ou fonte repetido ({obra['id']!r})")
        ids.add(obra["id"])
        fontes.add(obra["fonte"])
    return obras


def _campos_do_trecho(obra: dict) -> dict:
    return {"fonte_id": obra["id"], "idioma": obra["idioma"], "licenca": obra["licenca"],
            "ativo": obra["ativo"], "deslocamento": obra["deslocamento"], "arquivo": obra["arquivo"]}


def trechos_do_livro(pdf: Path, obra: dict) -> list:
    """Extrai os trechos do PDF. Guarda a página IMPRESSA (na citação) e a do PDF (pagina_pdf)."""
    trechos = []
    desloc = obra["deslocamento"]
    for numero, pagina in enumerate(PdfReader(str(pdf)).pages, start=1):
        impressa = numero - desloc if numero > desloc else numero
        texto = RAGServiceFastEmbed._clean_text(pagina.extract_text() or "")
        for trecho in _chunk_text(texto, chunk_size=1000, chunk_overlap=200) if texto else []:
            if len(trecho.strip()) > 50:
                trechos.append({
                    "text": trecho,
                    "source": obra["fonte"],
                    "file_type": "pdf",
                    "category": obra["categoria"],
                    "page": impressa,
                    "metadata": {"source": obra["fonte"], "file_type": "pdf", "category": obra["categoria"],
                                 "pagina_pdf": numero, **_campos_do_trecho(obra)},
                })
    return trechos


def _aplicar_obra_ao_trecho(doc: dict, obra: dict) -> bool:
    """Atualiza os campos do manifesto num trecho existente, sem reembedar. Devolve True se mudou algo."""
    meta = dict(doc.get("metadata", {}))
    novos = {**_campos_do_trecho(obra), "source": obra["fonte"], "category": obra["categoria"],
             "pagina_pdf": meta.get("pagina_pdf")}
    mudou = doc.get("category") != obra["categoria"] or any(
        k not in meta or meta[k] != v for k, v in novos.items())
    if mudou:
        doc["category"] = obra["categoria"]
        doc["metadata"] = {**meta, **novos, "category": obra["categoria"]}
    return mudou


def planejar(documentos: list, obras: list, pasta_livros: Path) -> dict:
    """Diz o que mudaria, sem gravar. Levanta ArquivoAusente se algum livro necessário não existe."""
    por_fonte = {obra["fonte"]: obra for obra in obras}
    no_indice = {}
    for doc in documentos:
        no_indice.setdefault(doc.get("source", ""), []).append(doc)

    remover = sorted(f for f in no_indice if f not in por_fonte)
    adicionar = [o for o in obras if o["fonte"] not in no_indice and o["ativo"]]
    refazer = [o for o in obras if o["fonte"] in no_indice and any(
        d.get("metadata", {}).get("deslocamento", o["deslocamento"]) != o["deslocamento"] for d in no_indice[o["fonte"]])]

    faltando = [str(Path(pasta_livros) / o["arquivo"]) for o in adicionar + refazer
                if not (Path(pasta_livros) / o["arquivo"]).is_file()]
    if faltando:
        raise ArquivoAusente("livro(s) necessário(s) não encontrado(s): " + ", ".join(faltando))
    return {"remover": remover, "adicionar": [o["fonte"] for o in adicionar],
            "refazer": [o["fonte"] for o in refazer]}


def sincronizar(pasta_indice, obras: list, pasta_livros, manifesto_sha256: str,
                remover_fora_do_manifesto: bool = True, refazer_existentes: bool = False) -> int:
    """Leva o índice ao estado do manifesto, obra por obra. Devolve quantas mudanças foram gravadas.

    Confere os livros necessários antes de gravar qualquer coisa. Rodar de novo não muda nada.
    refazer_existentes: re-extrai o livro mesmo que já esteja no índice (usado ao acrescentar um PDF avulso).
    """
    pasta_indice, pasta_livros = Path(pasta_indice), Path(pasta_livros)
    documentos, matriz, metadados = ler_arquivos_indice(pasta_indice)
    documentos = list(documentos)
    plano = planejar(documentos, obras, pasta_livros)
    modelo = None
    mudancas = 0

    def gravar():
        base = {"model_name": metadados["model_name"], "embedding_dim": int(matriz.shape[1]),
                "index_version": f"{date.today().isoformat()}-{manifesto_sha256[:12]}",
                "manifesto_sha256": manifesto_sha256}
        gravar_arquivos_indice(pasta_indice, documentos, matriz, base)

    def fora_da_fonte(fonte):
        return [i for i, d in enumerate(documentos) if d.get("source") != fonte]

    def embedar(obra):
        nonlocal modelo
        novos = trechos_do_livro(pasta_livros / obra["arquivo"], obra)
        if not novos:
            return novos, None
        if modelo is None:
            from fastembed import TextEmbedding
            modelo = TextEmbedding(model_name=metadados["model_name"])
        return novos, _normalizar(_embed_em_lotes(modelo, [t["text"] for t in novos]))

    for obra in obras:
        fonte = obra["fonte"]
        atuais = [i for i, d in enumerate(documentos) if d.get("source") == fonte]
        if not atuais:
            if not obra["ativo"]:
                continue
            novos, vetores = embedar(obra)
            if not novos:
                print(f"  ! {fonte}: nenhum texto extraído do PDF (pode ser imagem); nada alterado")
                continue
            documentos.extend(novos)
            matriz = np.vstack([matriz, vetores])
            print(f"  + {fonte}: {len(novos)} trechos")
            gravar()
            mudancas += 1
        elif refazer_existentes or fonte in plano["refazer"]:
            manter = fora_da_fonte(fonte)
            novos, vetores = embedar(obra)
            if not novos:
                print(f"  ! {fonte}: nenhum texto extraído do PDF; mantido como estava")
                continue
            documentos = [documentos[i] for i in manter] + novos
            matriz = np.vstack([matriz[manter], vetores])
            print(f"  ~ {fonte}: refeita a partir do PDF ({len(novos)} trechos)")
            gravar()
            mudancas += 1
        else:
            alterados = sum(_aplicar_obra_ao_trecho(documentos[i], obra) for i in atuais)
            if alterados:
                print(f"  ~ {fonte}: metadados atualizados em {alterados} trechos")
                gravar()
                mudancas += 1

    if remover_fora_do_manifesto:
        for fonte in plano["remover"]:
            manter = fora_da_fonte(fonte)
            removidos = len(documentos) - len(manter)
            documentos = [documentos[i] for i in manter]
            matriz = matriz[manter]
            print(f"  - {fonte}: {removidos} trechos removidos")
            gravar()
            mudancas += 1
    return mudancas


def _ler_manifesto(caminho: Path):
    bruto_bytes = caminho.read_bytes()
    obras = validar_manifesto(yaml.safe_load(bruto_bytes.decode("utf-8")))
    return obras, hashlib.sha256(bruto_bytes).hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", type=Path, nargs="?", help="modo antigo: acrescentar um livro")
    ap.add_argument("--fonte", help='Nome mostrado nas citações, ex.: "Woolfolk - The Only Astrology Book You\'ll Ever Need"')
    ap.add_argument("--categoria", default="astrology", choices=CATEGORIAS)
    ap.add_argument("--idioma", choices=IDIOMAS)
    ap.add_argument("--licenca", choices=LICENCAS)
    ap.add_argument("--deslocamento", type=int, default=0,
                    help="Páginas do PDF antes da página 1 impressa (Woolfolk: 15). Sem isso, a citação aponta a página errada.")
    ap.add_argument("--manifesto", type=Path, help="lê o manifesto (sem --sync só mostra o plano)")
    ap.add_argument("--sync", action="store_true", help="aplica o manifesto ao índice")
    ap.add_argument("--indice", type=Path, default=INDICE_PADRAO)
    ap.add_argument("--pasta-livros", type=Path, default=LIVROS_PADRAO)
    args = ap.parse_args()

    if args.manifesto:
        try:
            obras, sha = _ler_manifesto(args.manifesto)
            documentos, _, _ = ler_arquivos_indice(args.indice)
            plano = planejar(documentos, obras, args.pasta_livros)
        except (ManifestoInvalido, ArquivoAusente, ValueError, yaml.YAMLError) as e:
            print(f"Manifesto ou índice inválido: {e}")
            return 1
        ativas = sum(1 for o in obras if o["ativo"])
        print(f"Manifesto: {len(obras)} obras ({ativas} ativas, {len(obras) - ativas} inativas), sha {sha[:12]}")
        print(f"A remover ({len(plano['remover'])}): {plano['remover']}")
        print(f"A acrescentar: {plano['adicionar']}")
        print(f"A refazer (deslocamento): {plano['refazer']}")
        if not args.sync:
            print("Nada foi gravado. Rode com --sync para aplicar.")
            return 0
        try:
            mudancas = sincronizar(args.indice, obras, args.pasta_livros, sha)
        except (ManifestoInvalido, ArquivoAusente) as e:
            print(f"Nada foi gravado: {e}")
            return 1
        print(f"Índice sincronizado: {mudancas} mudança(s).")
        return 0

    if not args.pdf:
        ap.error("informe --manifesto ou um PDF")
    if not args.fonte or not args.idioma or not args.licenca:
        ap.error("para acrescentar um PDF, informe --fonte, --idioma e --licenca")
    obra = {"id": args.fonte.lower().replace(" ", "-")[:60], "fonte": args.fonte, "arquivo": args.pdf.name,
            "categoria": args.categoria, "idioma": args.idioma, "deslocamento": args.deslocamento,
            "licenca": args.licenca, "ativo": True}
    try:
        mudancas = sincronizar(args.indice, [obra], args.pdf.parent, "acrescentado-manualmente",
                               remover_fora_do_manifesto=False, refazer_existentes=True)
    except (ArquivoAusente, ValueError) as e:
        print(f"Nada foi gravado: {e}")
        return 1
    print(f"Índice atualizado: {mudancas} mudança(s) para '{args.fonte}'.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
