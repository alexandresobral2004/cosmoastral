#!/usr/bin/env python3
"""Extrai o conteúdo próprio do site (guias, textos do dia e numerologia) em trechos para o índice RAG.

Uso (dentro do backend):
    python scripts/extrai_conteudo_site.py             # conta os trechos por arquivo de origem, não grava
    python scripts/extrai_conteudo_site.py --aplicar   # troca os trechos do site no índice (idempotente)
Depois: python scripts/add_book_to_index.py --manifesto rag_sources.yaml --sync
(o --sync precisa vir depois do --aplicar: as duas entradas do site já têm que estar no índice).

Fica de fora: guia-astrologia/woolfolk-*.json (trecho do livro Woolfolk, que tem entrada própria),
e os campos `citacao` e `fontes` (citações em inglês ou de terceiros).
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))

from app.services.rag_service_fastembed import (  # noqa: E402
    _embed_em_lotes,
    _normalizar,
    gravar_arquivos_indice,
    ler_arquivos_indice,
)

RAIZ = BACKEND.parent
CONTEUDO = RAIZ / "src" / "content"
NUMEROLOGIA_DOCS = BACKEND / "docs" / "numerologia"
INDICE_PADRAO = BACKEND / "rag_index_fastembed"

FONTE_ASTROLOGIA = "Conteúdo CosmoAstral"
FONTE_NUMEROLOGIA = "Conteúdo CosmoAstral - Numerologia"
ARQUIVO_ASTROLOGIA = "src/content (guia-astrologia, lua.ts, ceu-de-hoje.ts)"
ARQUIVO_NUMEROLOGIA = "src/content (numero-do-dia.ts, numerologia/losango.json) e backend/docs/numerologia"

# fonte -> (id no manifesto, arquivo no manifesto, categoria)
ORIGENS_DO_SITE = {
    FONTE_ASTROLOGIA: ("conteudo_cosmoastral_astrologia", ARQUIVO_ASTROLOGIA, "astrology"),
    FONTE_NUMEROLOGIA: ("conteudo_cosmoastral_numerologia", ARQUIVO_NUMEROLOGIA, "numerology"),
}

# Lê um módulo TypeScript de conteúdo e imprime o valor exportado em JSON (sem executar o app).
NODE_TS = r"""
const [tsDir, arquivo] = process.argv.slice(-2);
const ts = require(tsDir);
const fs = require('fs');
const vm = require('vm');
const js = ts.transpileModule(fs.readFileSync(arquivo, 'utf8'),
  { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2019 } }).outputText;
const modulo = { exports: {} };
vm.runInNewContext(js, { module: modulo, exports: modulo.exports }, { timeout: 5000 });
process.stdout.write(JSON.stringify(modulo.exports));
"""

ROTULO_PERIODO = {"year": "Ano pessoal", "month": "Mês pessoal", "day": "Dia pessoal"}


def _ts_para_json(nome: str) -> dict:
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node não encontrado: ele é preciso para ler os arquivos .ts do site")
    ts_dir = RAIZ / "node_modules" / "typescript"
    if not ts_dir.is_dir():
        raise RuntimeError("typescript não instalado na raiz do projeto (npm install)")
    proc = subprocess.run([node, "-e", NODE_TS, str(ts_dir), str(CONTEUDO / nome)],
                          capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise RuntimeError(f"falha ao ler {nome}: {proc.stderr.strip()[:300]}")
    return json.loads(proc.stdout)


def _json(caminho: str) -> dict:
    return json.loads((CONTEUDO / caminho).read_text(encoding="utf-8"))


def _json_numerologia(nome: str) -> dict:
    return json.loads((NUMEROLOGIA_DOCS / nome).read_text(encoding="utf-8"))


def _perguntas(itens):
    return [f"Pergunta: {i['q']} Resposta: {i['a']}" for i in itens]


def _rotulo_guia(arquivo: str, it: dict) -> str:
    """Texto de um item de guia (JSON com `itens`). `citacao` e `fonte` ficam de fora."""
    if arquivo == "ascendente.json":
        return f"Ascendente em {it['signo']}: {it['resumo']}"
    if arquivo == "planetas-casas.json":
        return f"{it['planeta']} na casa {it['casa']}: {it['resumo']}"
    if arquivo == "casas.json":
        return f"Casa {it['casa']}: {it['resumo']}"
    if arquivo == "elementos.json":
        return f"Elemento {it['nome']}: {it['resumo']}"
    if arquivo == "hemisferios.json":
        return f"{it['nome']}: {it['resumo']}"
    return f"Modalidade {it['nome']}: {it['resumo']}"


def _origem_guia(arquivo: str):
    base = "guia-astrologia"
    return [(f"{base}/{arquivo}#{chave}", _rotulo_guia(arquivo, it))
            for chave, it in _json(f"{base}/{arquivo}")["itens"].items()]


def _origem_lua():
    dados = _ts_para_json("lua.ts")
    origem = []
    for s in dados["MOON_SIGNS"]:
        texto = (f"Lua em {s['name']} ({s['element']}, regida por {s['ruler']}). {s['lead']} {s['feelings']} "
                 f"Dicas para o dia: {' '.join(s['daily'])} Cuidado: {s['care']}")
        origem.append((f"lua.ts#signo/{s['slug']}", texto))
    for n, f in enumerate(dados["PHASE_GUIDE"], start=1):
        origem.append((f"lua.ts#fase/{n}", f"{f['nome']} (fase da Lua): {f['texto']}"))
    for n, texto in enumerate(_perguntas(dados["LUA_FAQ"]), start=1):
        origem.append((f"lua.ts#faq/{n}", texto))
    return origem


def _origem_ceu():
    """Céu de hoje. Dia universal é numerologia; o resto é astrologia (a origem separa as fontes)."""
    dados = _ts_para_json("ceu-de-hoje.ts")
    origem = []
    for planeta, texto in dados["PLANET_ROLE"].items():
        origem.append((f"ceu-de-hoje.ts#planeta/{planeta}", f"Papel de {planeta} no céu de hoje: {texto}"))
    for chave, aspecto in dados["ASPECT_MEANING"].items():
        origem.append((f"ceu-de-hoje.ts#aspecto/{chave}", f"Aspecto {aspecto['nome']}: {aspecto['texto']}"))
    for signo, texto in dados["MOON_SIGN"].items():
        origem.append((f"ceu-de-hoje.ts#lua-signo/{signo}", f"Lua em {signo} no céu de hoje: {texto}"))
    for fase, texto in dados["MOON_PHASE"].items():
        origem.append((f"ceu-de-hoje.ts#fase/{fase}", f"{fase}: {texto}"))
    for n, texto in enumerate(_perguntas(dados["FAQ"]), start=1):
        origem.append((f"ceu-de-hoje.ts#faq/{n}", texto))
    return origem


def _origem_ceu_numerologia():
    dados = _ts_para_json("ceu-de-hoje.ts")
    return [(f"ceu-de-hoje.ts#dia-universal/{n}", f"Dia universal {n}: {texto}")
            for n, texto in dados["UNIVERSAL_DAY"].items()]


def _origem_numero_do_dia():
    dados = _ts_para_json("numero-do-dia.ts")
    origem = []
    for n, it in dados["PERSONAL_NUMBER"].items():
        origem.append((f"numero-do-dia.ts#numero/{n}",
                       f"Número pessoal {n} ({it['tema']}): favorece {it['favorece']} Cautela: {it['cautela']}"))
    for chave, texto in dados["PERIOD_HELP"].items():
        origem.append((f"numero-do-dia.ts#periodo/{chave}", f"{ROTULO_PERIODO[chave]}: {texto}"))
    for n, texto in enumerate(_perguntas(dados["NUMERO_FAQ"]), start=1):
        origem.append((f"numero-do-dia.ts#faq/{n}", texto))
    return origem


def _origem_losango():
    dados = _json("numerologia/losango.json")
    origem = [("numerologia/losango.json#intro", f"{dados['titulo']}: {dados['intro']}"),
              ("numerologia/losango.json#aviso", f"Aviso sobre o losango: {dados['aviso']}")]
    for p in dados["partes"]:
        origem.append((f"numerologia/losango.json#{p['id']}",
                       f"{p['titulo']} ({p['onde']}). Cálculo: {p['calculo']} Período: {p['periodo']}"))
    return origem


def _origem_sintese_conjuncoes():
    j = _json_numerologia("sintese_conjuncoes_e_repeticoes.json")
    origem = [("sintese_conjuncoes_e_repeticoes.json#regra", f"Como ler as conjunções: {j['regra']['texto']}")]
    for par, it in j["pares"].items():
        origem.append((f"sintese_conjuncoes_e_repeticoes.json#par/{par}", f"Conjunção {par}: {it['texto']}"))
    origem.append(("sintese_conjuncoes_e_repeticoes.json#repeticao",
                   f"Repetições de números: {j['repeticao']['texto']}"))
    return origem


def _origem_sintese_dividas():
    j = _json_numerologia("sintese_dividas_carmicas.json")
    origem = [("sintese_dividas_carmicas.json#conceito", f"Dívida cármica (conceito): {j['conceito']['texto']}")]
    for num, it in j["dividas"].items():
        texto = f"Dívida cármica {it['fracao']} ({it['tema']}): {it['texto']} Lição: {it['licao']}"
        if "aniversario" in it:
            texto += f" No número de aniversário: {it['aniversario']['texto']}"
        origem.append((f"sintese_dividas_carmicas.json#divida/{num}", texto))
    return origem


def _origem_sintese_nome():
    j = _json_numerologia("sintese_leitura_do_nome.json")
    origem = []
    for chave, it in j["letras_chave"].items():
        origem.append((f"sintese_leitura_do_nome.json#letra/{chave}",
                       f"Letra-chave ({chave.replace('_', ' ')}): {it['texto']}"))
    for chave, it in j["inclusao"].items():
        origem.append((f"sintese_leitura_do_nome.json#inclusao/{chave}", f"Inclusão no nome ({chave}): {it['texto']}"))
    origem.append(("sintese_leitura_do_nome.json#planos", f"Planos de expressão do nome: {j['planos']['texto']}"))
    for plano, numeros in j["planos"]["grupos"].items():
        origem.append((f"sintese_leitura_do_nome.json#grupo/{plano}",
                       f"Números do plano {plano}: {' e '.join(str(n) for n in numeros)}"))
    for plano, texto in j["planos"]["significado"].items():
        origem.append((f"sintese_leitura_do_nome.json#significado/{plano}",
                       f"Significado do plano {plano}: {texto}"))
    return origem


def _origem_sintese_pitagorica():
    j = _json_numerologia("sintese_numerologia_pitagorica.json")
    origem = []
    for n, it in j["vibracoes"].items():
        origem.append((f"sintese_numerologia_pitagorica.json#vibracao/{n}",
                       f"Vibração {n}. Positivo: {it['positivo']} Negativo: {it['negativo']} "
                       f"Orientação: {it['orientacao']}"))
    for n, titulo in j["energia_cosmica"]["titulos"].items():
        origem.append((f"sintese_numerologia_pitagorica.json#energia/{n}",
                       f"Energia cósmica do {n}: {titulo}"))
    for n, palavras in j["palavras_abran"]["palavras"].items():
        origem.append((f"sintese_numerologia_pitagorica.json#palavras/{n}",
                       f"Palavras-chave do {n}: {palavras}"))
    for n, it in j["anos_pessoais"].items():
        origem.append((f"sintese_numerologia_pitagorica.json#ano-pessoal/{n}",
                       f"Ano pessoal {n}: {it['texto']}"))
    for chave, it in j["conceitos"].items():
        origem.append((f"sintese_numerologia_pitagorica.json#conceito/{chave}",
                       f"{chave.replace('_', ' ').capitalize()}: {it['texto']}"))
    return origem


def _origem_sintese_simbolismo():
    j = _json_numerologia("sintese_simbolismo_numerico.json")
    origem = [(f"sintese_simbolismo_numerico.json#numero/{n}", f"Símbolo do número {n}: {it['simbolo']}")
              for n, it in j["numeros"].items()]
    origem.append(("sintese_simbolismo_numerico.json#metodo", f"Método: {j['nota_metodo']['texto']}"))
    return origem


def _origens():
    """Cada entrada: (arquivo de origem para a contagem, fonte no índice, função que devolve (página, texto))."""
    guias = [(f"guia-astrologia/{a}", FONTE_ASTROLOGIA, (lambda a=a: _origem_guia(a)))
             for a in ("ascendente.json", "planetas-casas.json", "casas.json",
                       "elementos.json", "hemisferios.json", "modalidades.json")]
    return guias + [
        ("lua.ts", FONTE_ASTROLOGIA, _origem_lua),
        ("ceu-de-hoje.ts", FONTE_ASTROLOGIA, _origem_ceu),
        ("ceu-de-hoje.ts (dia universal)", FONTE_NUMEROLOGIA, _origem_ceu_numerologia),
        ("numero-do-dia.ts", FONTE_NUMEROLOGIA, _origem_numero_do_dia),
        ("numerologia/losango.json", FONTE_NUMEROLOGIA, _origem_losango),
        ("sintese_conjuncoes_e_repeticoes.json", FONTE_NUMEROLOGIA, _origem_sintese_conjuncoes),
        ("sintese_dividas_carmicas.json", FONTE_NUMEROLOGIA, _origem_sintese_dividas),
        ("sintese_leitura_do_nome.json", FONTE_NUMEROLOGIA, _origem_sintese_nome),
        ("sintese_numerologia_pitagorica.json", FONTE_NUMEROLOGIA, _origem_sintese_pitagorica),
        ("sintese_simbolismo_numerico.json", FONTE_NUMEROLOGIA, _origem_sintese_simbolismo),
    ]


def _metadados(fonte: str) -> dict:
    fonte_id, arquivo, categoria = ORIGENS_DO_SITE[fonte]
    return {"source": fonte, "file_type": "site", "category": categoria, "pagina_pdf": None,
            "fonte_id": fonte_id, "idioma": "pt", "licenca": "proprio", "ativo": True,
            "deslocamento": 0, "arquivo": arquivo}


def trechos_do_site() -> list:
    """Um trecho por item de conteúdo. Texto em uma linha, sem cortar, sem código."""
    trechos = []
    for _, fonte, funcao in _origens():
        for pagina, texto in funcao():
            texto = " ".join(texto.split())
            trechos.append({"text": texto, "source": fonte, "file_type": "site",
                            "category": ORIGENS_DO_SITE[fonte][2], "page": pagina,
                            "metadata": _metadados(fonte)})
    return trechos


def contagem_por_origem() -> dict:
    """Quantos trechos sai de cada arquivo de origem (para conferir com o número de itens)."""
    contagem = {}
    for nome, _, funcao in _origens():
        contagem[nome] = contagem.get(nome, 0) + len(funcao())
    return contagem


def _embutidor_padrao(nome_modelo: str):
    from fastembed import TextEmbedding

    modelo = TextEmbedding(model_name=nome_modelo, local_files_only=True)
    return lambda textos: _normalizar(_embed_em_lotes(modelo, textos))


def aplicar_ao_indice(pasta_indice, trechos: list, embutir=None) -> dict:
    """Troca os trechos do site no índice: remove os antigos das duas fontes do site e grava os novos.

    Os demais documentos e vetores ficam como estão. Rodar de novo termina no mesmo estado.
    """
    pasta_indice = Path(pasta_indice)
    documentos, matriz, metadados = ler_arquivos_indice(pasta_indice)
    fontes_do_site = {t["source"] for t in trechos}
    manter = [i for i, d in enumerate(documentos) if d.get("source") not in fontes_do_site]
    if embutir is None:
        embutir = _embutidor_padrao(metadados["model_name"])
    vetores = np.asarray(embutir([t["text"] for t in trechos]), dtype=np.float32)
    nova_matriz = np.vstack([matriz[manter], vetores]) if manter else vetores
    novos_docs = [documentos[i] for i in manter] + trechos
    digest = hashlib.sha256("\n".join(t["text"] for t in trechos).encode("utf-8")).hexdigest()
    base = {"model_name": metadados["model_name"], "embedding_dim": int(nova_matriz.shape[1]),
            "index_version": f"{date.today().isoformat()}-site-{digest[:12]}",
            "manifesto_sha256": metadados.get("manifesto_sha256")}
    gravar_arquivos_indice(pasta_indice, novos_docs, nova_matriz, base)
    return {"antes": len(documentos), "depois": len(novos_docs), "site": len(trechos)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--aplicar", action="store_true", help="grava os trechos do site no índice")
    ap.add_argument("--indice", type=Path, default=INDICE_PADRAO)
    args = ap.parse_args()

    trechos = trechos_do_site()
    for origem, total in contagem_por_origem().items():
        print(f"  {origem}: {total}")
    print(f"total de trechos do site: {len(trechos)}")
    if args.aplicar:
        resultado = aplicar_ao_indice(args.indice, trechos)
        print(f"índice: {resultado['antes']} -> {resultado['depois']} documentos "
              f"({resultado['site']} do site)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
