"""Dívidas cármicas: texto da obra, onde aparecem no mapa e interpretação por IA presa às fontes. Sem chamar IA."""
import re
from datetime import date, datetime

from app.services import numerology_karma as karma
from app.services import numerology_report as nr


def _map(day=16):
    return nr.calculate_unified_map("Ana Maria Lima", datetime(1990, 3, day), today=date(2026, 10, 15))


def test_cada_uma_das_quatro_dividas_tem_texto_licao_e_pagina_da_obra():
    data = karma.load_karma()
    assert data["fonte"]["autor"] == "Joy Woodward"
    for number in karma.DEBTS:
        blocks = karma.debt_blocks(number)
        assert [b["titulo"] for b in blocks][1] == "A lição"
        assert all(b["fonte"]["autor"] == "Joy Woodward" and b["fonte"]["paginas"] for b in blocks)
        assert karma.fraction(number) == f"{number}/{karma.reduced(number)}"


def test_acha_onde_a_divida_aparece_e_nao_repete_quando_o_dia_coincide():
    unified = _map(day=16)  # Eu Íntimo (consoantes) = 16 e dia de nascimento = 16
    assert karma.debts_of(unified) == [16]
    assert karma.origins(unified, 16) == ["Eu Íntimo", "Dia do nascimento"]
    assert karma.debts_of(_map(day=13)) == [13, 16]


def test_fontes_da_divida_trazem_a_obra_e_a_vibracao_do_numero_reduzido():
    sources = karma.debt_sources(16)
    assert [s["id"] for s in sources] == [f"F{i}" for i in range(1, len(sources) + 1)]
    assert sources[0]["citacao"].startswith("Woodward") and any("Machado" in s["citacao"] for s in sources)
    assert all(s["chave"] and s["secao"] == "karma" for s in sources)


def _generate(calls):
    def generate(**kwargs):
        calls.append(kwargs)
        return "Primeiro parágrafo. [F2]\n\nSegundo parágrafo. [F3]"
    return generate


def test_interpretacao_usa_so_as_fontes_da_divida_e_os_dados_de_onde_ela_aparece():
    unified, calls = _map(), []
    result = karma.interpret(unified, "Ana Maria Lima", "1990-03-16", 16, _generate(calls))
    prompt = calls[0]["user_prompt"]
    assert "16/7" in prompt and "Eu Íntimo, Dia do nascimento" in prompt
    assert "[F1]" in prompt and "segundo a obra" in prompt
    assert "[F" not in result["texto"] and result["descartados"] == 0
    assert result["input_hash"] == karma.input_hash(unified, "Ana Maria Lima", "1990-03-16", 16)


def test_interpretacao_sem_fonte_e_recusada():
    try:
        karma.interpret(_map(), "Ana Maria Lima", "1990-03-16", 16, lambda **_: "Texto solto.\n\nOutro solto.")
    except ValueError:
        return
    raise AssertionError("deveria recusar texto sem fonte")


def test_hash_muda_quando_a_origem_da_divida_muda():
    a = karma.input_hash(_map(day=16), "Ana Maria Lima", "1990-03-16", 16)
    b = karma.input_hash(_map(day=5), "Ana Maria Lima", "1990-03-05", 16)
    assert a != b
