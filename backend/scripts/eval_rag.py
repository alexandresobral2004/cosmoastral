#!/usr/bin/env python3
"""Avaliação da busca e da recusa do chat (somente leitura).

Carrega o índice existente em rag_index_fastembed/ e, para cada pergunta de tests/fixtures/chat_eval.yaml, roda
o mesmo caminho do chat: classificação de tema (palavras-chave, sem Jev), busca com o filtro de categoria e
seleção dos trechos (chat_service.select_sources). Não chama IA, não chama o Jev, não grava no banco nem no índice.

Métricas:
  (a) tema certo: a classificação bate com a categoria esperada (astrologia e numerologia aceitam 'ambos');
  (b) acerto no top: a obra esperada (quando informada) ou a categoria esperada aparece entre os trechos enviados à IA;
  (c) fora do tema recusado: o classificador recusa a pergunta (sem busca e sem IA).

Uso:
  python scripts/eval_rag.py [--saida <arquivo.json>] [--top-k 6]
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

BACKEND = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND))

FIXTURE = BACKEND / "tests" / "fixtures" / "chat_eval.yaml"
INDEX_DIR = BACKEND / "rag_index_fastembed"
SAIDA_PADRAO = BACKEND / ".eval_out" / "eval_rag.json"  # dentro do repositório, fora do git (.gitignore)
TEMAS_ACEITOS = {"astrology": {"astrologia", "ambos"}, "numerology": {"numerologia", "ambos"}}


def carregar_servico():
    from app.services.rag_service_fastembed import RAGServiceFastEmbed, HAS_FASTEMBED

    if not HAS_FASTEMBED:
        raise RuntimeError("fastembed não está instalado no ambiente do backend (.venv)")

    meta = json.loads((INDEX_DIR / "metadata.json").read_text(encoding="utf-8"))
    servico = RAGServiceFastEmbed(
        docs_path=str(BACKEND / "docs"),
        index_path=str(INDEX_DIR),
        groq_api_key=None,
        bge_model_name=meta["model_name"],
    )
    if not servico.load_index():
        raise RuntimeError("índice não carregou (ver mensagens acima)")
    return servico


def avaliar(servico, perguntas, top_k):
    from app.services.chat_service import CATEGORIA_DA_BUSCA, SEARCH_K, classify_topic, select_sources

    linhas = []
    for item in perguntas:
        categoria = item["categoria"]
        tema = classify_topic(item["pergunta"])  # sem Jev: palavras-chave
        recusada = tema.categoria == "fora_do_tema"
        resultados = [] if recusada else servico._search_recovering_index(
            item["pergunta"], SEARCH_K, CATEGORIA_DA_BUSCA[tema.categoria])
        top = [
            {
                "source": r.get("source"),
                "category": r.get("category"),
                "score": round(float(r.get("score", 0.0)), 4),
            }
            for r in select_sources(resultados, limit=top_k)
        ]
        obra = item.get("obra")
        linhas.append({
            "id": item["id"],
            "categoria": categoria,
            "pergunta": item["pergunta"],
            "tema_classificado": tema.categoria,
            "escopo": tema.escopo,
            "recusada": recusada,
            "tema_certo": recusada if categoria == "fora_do_tema" else tema.categoria in TEMAS_ACEITOS[categoria],
            "obra_esperada": obra,
            "acerto_obra": (bool(obra) and any(t["source"] == obra for t in top)) if obra else None,
            "acerto_categoria": any(t["category"] == categoria for t in top),
            "top": top,
        })
    return linhas


def resumir(linhas):
    dentro = [l for l in linhas if l["categoria"] != "fora_do_tema"]
    fora = [l for l in linhas if l["categoria"] == "fora_do_tema"]
    com_obra = [l for l in dentro if l["obra_esperada"]]
    return {
        "perguntas_total": len(linhas),
        "dentro_do_tema": len(dentro),
        "tema_classificado_certo": sum(l["tema_certo"] for l in dentro),
        "acerto_categoria_top": sum(l["acerto_categoria"] for l in dentro),
        "com_obra_esperada": len(com_obra),
        "acerto_obra_top": sum(bool(l["acerto_obra"]) for l in com_obra),
        "fora_do_tema": len(fora),
        "fora_recusada": sum(l["recusada"] for l in fora),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--saida", default=str(SAIDA_PADRAO), help="JSON de saída (padrão: backend/.eval_out/eval_rag.json)")
    parser.add_argument("--top-k", type=int, default=6, help="trechos enviados à IA (padrão: 6)")
    args = parser.parse_args()

    perguntas = yaml.safe_load(FIXTURE.read_text(encoding="utf-8"))
    servico = carregar_servico()
    linhas = avaliar(servico, perguntas, args.top_k)
    resumo = resumir(linhas)

    saida = {
        "executado_em": datetime.now(timezone.utc).isoformat(),
        "classificador": "palavras-chave (sem Jev)",
        "modelo_embedding": servico.bge_model_name,
        "documentos_no_indice": len(servico.documents),
        "top_k": args.top_k,
        "resumo": resumo,
        "perguntas": linhas,
    }
    caminho = Path(args.saida)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(saida, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    print(f"gravado em: {caminho}")


if __name__ == "__main__":
    main()
