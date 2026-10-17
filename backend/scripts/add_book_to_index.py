#!/usr/bin/env python3
"""Acrescenta UM livro (PDF) ao índice RAG sem reconstruir o resto.

A reconstrução total (rebuild_rag_index.py) só lê as pastas docs/numerologia/tarot; como os PDFs de numerologia
não ficam no projeto, ela apagaria esses livros do índice. Este script carrega o índice atual, troca só as
entradas do livro informado e grava de volta, guardando a PÁGINA REAL do PDF (o índice comum guarda só o
número do trecho).

Uso (dentro do backend):
    python scripts/add_book_to_index.py <pdf> --fonte "Autor - Título" [--categoria astrology|numerology]
"""
import argparse
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.rag_service_fastembed import _chunk_text, get_rag_service  # noqa: E402

try:
    from pypdf import PdfReader
except ImportError:  # PyPDF2 é o que a imagem do backend traz
    from PyPDF2 import PdfReader


def book_chunks(pdf: Path, fonte: str, categoria: str, service, deslocamento: int = 0) -> list:
    chunks = []
    for numero, page in enumerate(PdfReader(str(pdf)).pages, start=1):
        # Página IMPRESSA = página do PDF - deslocamento (capa e sumário). Antes do deslocamento, mantém a do PDF.
        impressa = numero - deslocamento if numero > deslocamento else numero
        text = service._clean_text(page.extract_text() or "")
        for trecho in _chunk_text(text, chunk_size=1000, chunk_overlap=200) if text else []:
            if len(trecho.strip()) > 50:
                chunks.append({
                    "text": trecho,
                    "source": fonte,
                    "file_type": "pdf",
                    "category": categoria,
                    "page": impressa,  # é a que aparece nas citações
                    "metadata": {"source": fonte, "file_type": "pdf", "category": categoria, "arquivo": pdf.name,
                                 "pagina_pdf": numero},
                })
    return chunks


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--fonte", required=True, help='Nome mostrado nas citações, ex.: "Woolfolk - The Only Astrology Book You\'ll Ever Need"')
    ap.add_argument("--categoria", default="astrology", choices=["astrology", "numerology"])
    ap.add_argument("--deslocamento", type=int, default=0,
                    help="Páginas do PDF antes da página 1 impressa (Woolfolk: 15). Sem isso, a citação aponta a página errada.")
    args = ap.parse_args()

    service = get_rag_service()
    if not service.documents or service.embeddings_matrix is None:
        print("Índice atual não carregou; abortando para não sobrescrevê-lo.")
        return 1
    antes = len(service.documents)

    novos = book_chunks(args.pdf, args.fonte, args.categoria, service, args.deslocamento)
    if not novos:
        print("Nenhum texto extraído do PDF (talvez seja imagem); nada foi alterado.")
        return 1

    manter = [i for i, d in enumerate(service.documents) if d.get("source") != args.fonte]
    docs = [service.documents[i] for i in manter]
    matriz = service.embeddings_matrix[manter]

    print(f"Gerando embeddings de {len(novos)} trechos...")
    # Em lotes pequenos: tudo de uma vez estoura a memória do container (saída 137).
    vetores = np.vstack([
        np.array(list(service.embedding_model.embed([d["text"] for d in novos[i:i + 50]], batch_size=8)))
        for i in range(0, len(novos), 50)
    ])

    service.documents = docs + novos
    service.embeddings_matrix = np.vstack([matriz, vetores])
    service.save_index()
    print(f"Índice: {antes} -> {len(service.documents)} documentos (+{len(novos)} de '{args.fonte}').")
    return 0


if __name__ == "__main__":
    sys.exit(main())
