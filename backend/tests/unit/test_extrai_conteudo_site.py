"""Extrator do conteúdo próprio do site para o índice RAG (backend/scripts/extrai_conteudo_site.py)."""
import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from app.services import rag_service_fastembed as rag

BACKEND = Path(__file__).resolve().parents[2]
CONTEUDO = BACKEND.parent / "src" / "content"
SCRIPT = BACKEND / "scripts" / "extrai_conteudo_site.py"
MANIFESTO = BACKEND / "rag_sources.yaml"
PROIBIDOS = ("{", "}", "export ", "const ", "import ", "=>", "[", "]")


@pytest.fixture(scope="module")
def extrator():
    spec = importlib.util.spec_from_file_location("extrai_conteudo_site", SCRIPT)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


@pytest.fixture(scope="module")
def trechos(extrator):
    return extrator.trechos_do_site()


def _json(caminho):
    return json.loads((CONTEUDO / caminho).read_text(encoding="utf-8"))


def test_cada_trecho_tem_os_campos_obrigatorios(extrator, trechos):
    fontes_validas = {extrator.FONTE_ASTROLOGIA: "astrology", extrator.FONTE_NUMEROLOGIA: "numerology"}
    assert trechos, "o extrator não devolveu trechos"
    for t in trechos:
        assert t["source"] in fontes_validas
        assert t["category"] == fontes_validas[t["source"]]
        assert isinstance(t["page"], str) and t["page"].strip()
        meta = t["metadata"]
        assert meta["idioma"] == "pt"
        assert meta["licenca"] == "proprio"
        assert meta["ativo"] is True
        assert meta["deslocamento"] == 0
        assert meta["arquivo"] in (extrator.ARQUIVO_ASTROLOGIA, extrator.ARQUIVO_NUMEROLOGIA)


def test_nenhum_trecho_vazio(trechos):
    for t in trechos:
        assert len(t["text"].strip()) >= 20, t["page"]


def test_nenhum_trecho_contem_sintaxe_de_codigo(trechos):
    for t in trechos:
        for marca in PROIBIDOS:
            assert marca not in t["text"], f"{t['page']} contém {marca!r}"


def test_contagem_bate_com_os_itens_da_origem(extrator, trechos):
    contagem = extrator.contagem_por_origem()
    guia = "guia-astrologia"
    assert contagem[f"{guia}/ascendente.json"] == len(_json(f"{guia}/ascendente.json")["itens"])
    assert contagem[f"{guia}/planetas-casas.json"] == len(_json(f"{guia}/planetas-casas.json")["itens"])
    assert contagem[f"{guia}/casas.json"] == len(_json(f"{guia}/casas.json")["itens"])
    assert contagem[f"{guia}/elementos.json"] == len(_json(f"{guia}/elementos.json")["itens"])
    assert contagem[f"{guia}/hemisferios.json"] == len(_json(f"{guia}/hemisferios.json")["itens"])
    assert contagem[f"{guia}/modalidades.json"] == len(_json(f"{guia}/modalidades.json")["itens"])
    lua = extrator._ts_para_json("lua.ts")
    assert contagem["lua.ts"] == len(lua["MOON_SIGNS"]) + len(lua["PHASE_GUIDE"]) + len(lua["LUA_FAQ"])
    losango = _json("numerologia/losango.json")
    assert contagem["numerologia/losango.json"] == 2 + len(losango["partes"])
    assert contagem["numero-do-dia.ts"] == len(extrator._ts_para_json("numero-do-dia.ts")["PERSONAL_NUMBER"]) + \
        len(extrator._ts_para_json("numero-do-dia.ts")["PERIOD_HELP"]) + \
        len(extrator._ts_para_json("numero-do-dia.ts")["NUMERO_FAQ"])
    assert sum(contagem.values()) == len(trechos)


def test_woolfolk_fica_de_fora(trechos):
    assert not any("woolfolk" in t["page"].lower() for t in trechos)


def test_aplicar_e_idempotente_e_preserva_outras_fontes(extrator, trechos, tmp_path):
    pasta = tmp_path / "indice"
    outros = [{"text": f"Livro X trecho {i}, texto suficientemente longo para o índice.", "source": "Livro X",
               "file_type": "pdf", "category": "astrology", "page": i,
               "metadata": {"source": "Livro X"}} for i in range(2)]
    matriz = np.eye(2, 8, dtype=np.float32)
    rag.gravar_arquivos_indice(pasta, outros, matriz, {"model_name": "m", "embedding_dim": 8,
                                                        "index_version": "teste"})

    def falso(textos):
        return np.ones((len(textos), 8), dtype=np.float32)

    extrator.aplicar_ao_indice(pasta, trechos, embutir=falso)
    docs1, mat1, _ = rag.ler_arquivos_indice(pasta)
    extrator.aplicar_ao_indice(pasta, trechos, embutir=falso)
    docs2, mat2, meta2 = rag.ler_arquivos_indice(pasta)

    assert len(docs2) == len(outros) + len(trechos)
    assert len(docs1) == len(docs2)
    assert meta2["num_documents"] == len(docs2)
    assert [d for d in docs2 if d["source"] == "Livro X"] == outros
    assert mat2.shape == (len(docs2), 8)
    assert np.allclose(mat2[:2], np.eye(2, 8, dtype=np.float32))


def test_manifesto_tem_as_duas_entradas_do_site(extrator):
    import yaml

    bruto = yaml.safe_load(MANIFESTO.read_text(encoding="utf-8"))
    obras = {o["fonte"]: o for o in bruto["obras"]}
    for fonte, arquivo, categoria in (
        (extrator.FONTE_ASTROLOGIA, extrator.ARQUIVO_ASTROLOGIA, "astrology"),
        (extrator.FONTE_NUMEROLOGIA, extrator.ARQUIVO_NUMEROLOGIA, "numerology"),
    ):
        obra = obras[fonte]
        assert obra["arquivo"] == arquivo
        assert obra["categoria"] == categoria
        assert obra["idioma"] == "pt"
        assert obra["licenca"] == "proprio"
        assert obra["deslocamento"] == 0
        assert obra["ativo"] is True
