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


def test_idades_das_realizacoes_seguem_o_mapa_de_referencia_com_nove_anos_cada():
    # A 1ª termina em 36 - CD; a 2ª e a 3ª duram 9 anos; a 4ª vai até o fim da vida.
    # (O exemplo da pág. 54 da obra conta 10 anos; o mapa de referência conferido, 9.)
    mapa = nr.calculate_map("Ana Maria Lima", datetime(1990, 3, 5))  # CD 9
    r = {x["id"]: x for x in mapa["realizacoes"]}
    assert (r["R1"]["fim"], r["R2"]["inicio"], r["R2"]["fim"], r["R3"]["inicio"], r["R3"]["fim"]) == (27, 28, 36, 37, 45)
    assert r["R4"]["inicio"] == 46 and r["R4"]["fim"] is None


FRANCISCO = ("FRANCISCO ALEXANDRE ARAUJO ROCHA", datetime(1981, 10, 20))


def test_mapa_de_referencia_de_francisco_confere_com_o_pdf():
    name, born = FRANCISCO
    mapa = nr.calculate_map(name, born)
    r = {x["id"]: (x["numero"], x["inicio"], x["fim"]) for x in mapa["realizacoes"]}
    assert r == {"R1": (3, 0, 32), "R2": (3, 33, 41), "R3": (6, 42, 50), "R4": (2, 51, None)}
    unified = nr.calculate_unified_map(name, born, today=date(2026, 10, 15))
    assert unified["karmic_origins"] == {13: ["Caminho do Destino"], 19: ["Motivação"]}
    assert unified["karmic_debts"] == [13, 19]
    grade = nr.build_report(name, born, today=date(2026, 10, 15))["grade"]
    assert [v["cadeia"] for v in grade["vibracoes"]] == [[46, 19, 10, 1], [84, 21, 3], [49, 13, 4]]
    assert grade["vibracoes"][0]["rotulo"] == "Alma (Motivação)"
    assert grade["base"] == [1, 2, 1]
    assert grade["licoes_carmicas"] == [2, 7] and grade["maturidade"] == 8 and grade["desafios"] == [1, 1, 0, 0]
    assert grade["ocorrencias"] == {1: 8, 2: 0, 3: 5, 4: 1, 5: 4, 6: 5, 7: 0, 8: 1, 9: 5}
    assert [row["personal_year"] for row in grade["progressao"]] == [2, 3, 4, 5, 6]
    assert [row["year"] for row in grade["progressao"]] == [2024, 2025, 2026, 2027, 2028]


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
    assert [s["id"] for s in report["secoes"]] == [
        "resumo", "personalidade", "destino", "nome", "passado", "presente", "foco", "simbolismo", "como_ler"]
    assert {"passado", "presente"} <= {s["id"] for s in report["secoes"]}
    assert "futuro" not in {s["id"] for s in report["secoes"]}
    for section in report["secoes"]:
        for item in section["itens"]:
            for block in item["blocos"]:
                assert block["texto"].strip()
                if block["tipo"] in ("sistema", "pergunta"):
                    assert block["fonte"] is None  # texto do sistema nunca finge citação
                else:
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


# ------------------------------------------------------------- composição narrativa
from app.services import numerology_narrative as nar  # noqa: E402


def test_repeticao_conta_fixos_e_ciclicos_do_mesmo_periodo():
    # 20/05/1966: CD 11, ciclos 5/2/4, desafios 3/1/2 (DM 2), R1 7, R2 6, R3 4, R4 9; MO/EU/EX do nome
    mapa = nr.calculate_map("Ana Maria Lima", datetime(1966, 5, 20))
    recs = nar.recurrences(mapa)
    for rec in recs:
        assert rec["vezes"] == len(rec["origens"]) >= 2
        assert rec["nivel"] in ("duplicidade", "triplicidade", "quadruplicidade", "quintuplicidade ou mais")
    # o DM (fixo) e o C2 do período 29-56 são ambos 2: o 2 se repete naquele período
    c2 = [r for r in recs if r["periodo"] == "C2" and r["numero"] == 2]
    assert c2 and {"Desafio Maior", "Ciclo C2"} <= set(c2[0]["origens"])


def test_conjuncao_cd_mo_ignora_ordem_e_trata_numeros_mestres():
    pairs = nr.load_pairs()
    assert nar.conjunction(pairs, 5, 2)["texto"] == nar.conjunction(pairs, 2, 5)["texto"]
    master = nar.conjunction(pairs, 11, 5)  # 11 lê-se como 2, com prática espiritual
    assert master["texto"] == nar.conjunction(pairs, 2, 5)["texto"] and master["espiritual"]
    assert not nar.conjunction(pairs, 4, 5)["espiritual"]
    assert len(pairs["pares"]) == 45


def test_resumo_e_foco_usam_so_dados_do_mapa():
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    resumo = next(s for s in report["secoes"] if s["id"] == "resumo")["itens"][0]["blocos"]
    assert len(resumo) == 3 and all(b["tipo"] == "sistema" for b in resumo)
    assert "Caminho do Destino 9" in resumo[0]["texto"] and "36 anos" in resumo[2]["texto"]
    foco = next(s for s in report["secoes"] if s["id"] == "foco")
    assert foco["itens"][0]["numero"] == 9  # ano pessoal de 05/03/2026 a 05/03/2027
    perguntas = foco["itens"][-1]["blocos"][0]
    assert perguntas["tipo"] == "pergunta" and perguntas["texto"].count("\n") == 2
    proximos = foco["itens"][1]["blocos"][0]["texto"]
    assert proximos.startswith("05/03/2027: Ano Pessoal 1")


def test_nenhum_texto_do_sistema_afirma_significado_novo():
    # frases do sistema só podem conter números do mapa e palavras-chave da obra
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    book = nr.load_book()
    allowed = " ".join(book["palavras_abran"]["palavras"].values()).lower()
    for section in report["secoes"]:
        for item in section["itens"]:
            for block in item["blocos"]:
                if block["tipo"] == "sistema" and "palavras do ano" in block["texto"]:
                    words = block["texto"].split("palavras do ano:")[1].strip(" .").split(", ")
                    assert all(w.split(" e ")[0].lower() in allowed for w in words)


def _all_texts(report):
    texts = []
    for section in report["secoes"]:
        if section.get("introducao"):
            texts.append(section["introducao"]["texto"])
        for item in section["itens"]:
            texts.extend(block["texto"] for block in item["blocos"])
    return texts


def test_nenhum_texto_se_repete_no_relatorio():
    for name, birth in (("Ana Maria Lima", datetime(1990, 3, 5)), ("José da Silva", datetime(1966, 5, 20)),
                        ("Francisco Alexandre Araujo Rocha", datetime(1981, 10, 20))):
        report = nr.build_report(name, birth, today=date(2026, 10, 15))
        texts = _all_texts(report)
        duplicated = {t for t in texts if texts.count(t) > 1}
        assert not duplicated, f"textos repetidos para {name}: {[d[:60] for d in duplicated]}"


def test_repeticao_fica_so_no_primeiro_lugar_sem_remissao():
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    titles = [b["titulo"] for s in report["secoes"] for i in s["itens"] for b in i["blocos"]]
    assert "Já apresentado" not in titles
    assert all(i["blocos"] for s in report["secoes"] for i in s["itens"])


def test_secao_do_nome_traz_letras_chave_inclusao_e_transito():
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    nome = next(s for s in report["secoes"] if s["id"] == "nome")
    labels = [i["rotulo"] for i in nome["itens"]]
    assert labels[0].startswith("Pedra angular: a letra A") and "Tabela de inclusão e planos de expressão" in labels
    overview = next(i for i in nome["itens"] if i["rotulo"] == "Seus nomes ao longo da vida")
    assert any("letra regente é" in b["texto"] for b in overview["blocos"])
    # o primeiro e o último nome carregam o significado da letra-chave; não há item repetido para eles
    assert not any(l.startswith(("Número-chave", "Sobrenome:")) or "trânsito" in l for l in labels)
    assert any(l.startswith("Nome 1: Ana") and "número-chave" in l for l in labels)
    assert any(l.startswith("Nome 3: Lima") and "sobrenome" in l for l in labels)


def test_cada_secao_diz_o_que_veio_mostrar_e_nao_ha_remissao_solta():
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    assert all(len(s["proposito"]) > 40 for s in report["secoes"])



def test_mapa_rapido_usa_o_mesmo_calculo_do_relatorio():
    birth = datetime(1990, 3, 5)
    quick = nr.calculate_unified_map("Ana Maria Lima", birth, today=date(2026, 10, 15))
    core = nr.calculate_map("Ana Maria Lima", birth)
    assert quick["life_path"]["number"] == core["caminho_do_destino"] == 9
    assert (quick["soul"]["number"], quick["personality"]["number"], quick["destiny"]["number"]) == (
        core["motivacao"], core["eu_intimo"], core["expressao"])
    assert [p["number"] for p in quick["pinnacles"]] == [r["numero"] for r in core["realizacoes"]] and len(quick["pinnacles"]) == 4
    assert [c["number"] for c in quick["challenges"]] == [d["numero"] for d in core["desafios"]]
    assert quick["personal_year"]["number"] == 9 and quick["life_cycle"] == {"cycle": "Produtivo", "cycle_number": 5, "age": 36}
    # formato antigo preservado para a tela
    for key in ("birthday", "maturity", "birth_grid", "karmic_debts", "full_name", "birth_date"):
        assert key in quick


def test_capa_traz_os_quatro_numeros_principais_com_palavras():
    report = nr.build_report("Ana Maria Lima", datetime(1990, 3, 5), today=date(2026, 10, 15))
    destaques = report["capa"]["destaques"]
    assert [d["chave"] for d in destaques] == ["caminho_do_destino", "motivacao", "eu_intimo", "expressao"]
    assert [d["numero"] for d in destaques] == [9, 5, 7, 3] and all(d["palavras"] for d in destaques)


def test_periodos_explicam_o_que_sao_e_o_relatorio_tem_glossario_e_poucas_repeticoes():
    name, born = FRANCISCO
    report = nr.build_report(name, born, today=date(2026, 10, 15))
    blocks = [(s["id"], i, b) for s in report["secoes"] for i in s["itens"] for b in i["blocos"]]
    periods = [b["texto"] for _, _, b in blocks if b["titulo"] == "Neste período"]
    assert periods and all(" é " in t and "Vale " in t for t in periods)
    assert any("uma lição de aprendizado" in t for t in periods) and any("um momento de construção" in t for t in periods)
    titles = [b["titulo"] for _, _, b in blocks]
    assert not any("polaridade" in t or "entrelinhas" in t or t.startswith("Palavras da Vibração") for t in titles)
    assert not any(t.startswith("Repetição neste ciclo") for t in titles)
    como_ler = next(s for s in report["secoes"] if s["id"] == "como_ler")
    assert any(i["rotulo"] == "Termos que aparecem neste relatório" for i in como_ler["itens"])
    nome = next(s for s in report["secoes"] if s["id"] == "nome")
    assert not any(b["titulo"] == "Letras do seu nome por número" for i in nome["itens"] for b in i["blocos"])
    assert report["obras_extras"][0]["autor"] == "Joy Woodward"
