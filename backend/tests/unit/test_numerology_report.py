"""Nome e data fictícios. Valores conferidos pelas regras do cap. 3 da obra (págs. 51-59)."""
from datetime import date, datetime

import pytest

from app.services import numerology_report as nr

BIRTH = datetime(1966, 5, 20)  # exemplo da obra (pág. 53): dia 2, mês 5, ano 22 -> 4, destino 11


def test_data_do_exemplo_da_obra():
    mapa = nr.calculate_map("Ana Maria Lima", BIRTH)
    assert mapa["caminho_do_destino"] == 11  # 2 + 5 + 4, sem reduzir o 11
    assert [c["numero"] for c in mapa["ciclos"]] == [5, 2, 4]  # mês, dia, ano
    assert [d["numero"] for d in mapa["desafios"]] == [3, 1, 2]  # |2-5|, |5-4|, |3-1|
    assert [r["numero"] for r in mapa["realizacoes"]] == [7, 6, 4, 9]  # 2+5, 2+4, 7+6=13->4, 5+4


def test_idades_das_realizacoes_seguem_36_menos_cd():
    # Exemplo da obra (pág. 54): CD 3 -> R1 até 33, R2 34-43, R3 44-53, R4 acima de 53
    mapa = nr.calculate_map("Ana Maria Lima", datetime(1990, 3, 5))  # dia 5, mês 3, ano 1+9+9+0=19->1 -> CD 9
    r = {x["id"]: x for x in mapa["realizacoes"]}
    assert (r["R1"]["fim"], r["R2"]["inicio"], r["R2"]["fim"], r["R3"]["fim"]) == (27, 28, 37, 47)
    assert r["R4"]["inicio"] == 48 and r["R4"]["fim"] is None


def test_exemplo_do_ano_pessoal_da_obra():
    # pág. 54: nascido em 8 de fevereiro, ano pessoal de 1996 = 8
    assert nr.personal_year(datetime(1950, 2, 8), 1996) == 8


def test_ano_pessoal_vai_de_aniversario_a_aniversario():
    periods = nr.personal_year_periods(datetime(1990, 9, 6), date(2002, 3, 1), before=0, after=0)
    assert periods[0]["ano"] == 2001  # ainda não fez aniversário em 2002
    assert (periods[0]["inicio"], periods[0]["fim"]) == ("2001-09-06", "2002-09-06")


def test_nome_reduz_cada_palavra_antes_de_somar():
    # JOSÉ DA SILVA (pág. 52): vogais 4 e consoantes 5 pelos valores da própria obra
    mapa = nr.calculate_map("José da Silva", BIRTH)
    assert (mapa["motivacao"], mapa["eu_intimo"]) == (4, 5)


def test_relatorio_cita_a_obra_em_todos_os_trechos():
    report = nr.build_report("Ana Maria Lima", BIRTH, today=date(2026, 10, 15))
    assert [s["id"] for s in report["secoes"]][:2] == ["personalidade", "destino"]
    assert {"passado", "presente", "futuro"} <= {s["id"] for s in report["secoes"]}
    for section in report["secoes"]:
        for item in section["itens"]:
            for block in item["blocos"]:
                assert block["texto"].strip()
                assert block["fonte"]["paginas"].startswith("p")
    presente = next(s for s in report["secoes"] if s["id"] == "presente")
    assert any(i["rotulo"].startswith("Ano Pessoal") for i in presente["itens"])


@pytest.mark.parametrize("number", [1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22])
def test_todas_as_vibracoes_tem_sintese(number):
    kinds = {b["tipo"] for b in nr.vibration_blocks(number)}
    assert {"palavras", "positivo", "negativo", "orientacao"} <= kinds


def test_desafio_zero_tem_topico_proprio():
    blocks = nr.vibration_blocks(0)
    assert blocks[0]["titulo"] == "Desafio com Zero"
    assert blocks[0]["fonte"]["paginas"] == "pp. 173-174"


def test_camada_simbolica_cita_outra_obra_e_nao_muda_o_calculo():
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    section = next(s for s in report["secoes"] if s["id"] == "simbolismo")
    assert section["itens"]
    for item in section["itens"]:
        block = item["blocos"][0]
        assert block["tipo"] == "simbolo"
        assert block["fonte"]["autor"] == "José Laércio do Egito"
        assert block["fonte"]["paginas"].startswith("p")
    # o cálculo segue a mesma tabela pitagórica
    assert report["mapa"] == nr.calculate_map("Ana Maria Lima", datetime(1990, 3, 5))
    assert "pitagórica" in report["nota_metodo"]["texto"]
    assert report["nota_metodo"]["fonte"]["autor"] == "Regina Maria Azevedo"


def test_rotulo_de_paginas_nao_inventa_intervalo():
    assert nr._pages_label([15, 16, 138]) == "pp. 15-16 e 138"
    assert nr._pages_label([34]) == "p. 34"
    assert nr._pages_label([34, 35]) == "pp. 34-35"
    assert nr._pages_label([14, 18]) == "pp. 14 e 18"
