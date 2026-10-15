"""Exemplo "Fernando da Silva" do livro (R. M. Azevedo): números conferidos nas págs. 22-29."""
from app.services import numerology_letters as nl

NAME = "Fernando da Silva"
GROUPS = {"fisico": [4, 5], "mental": [1, 8], "emocional": [2, 3, 6], "intuitivo": [7, 9]}


def test_letras_chave_do_exemplo_do_livro():
    keys = nl.key_letters(NAME)
    assert keys["pedra_angular"] == {"letra": "F", "numero": 6}
    assert keys["desejo_instintivo"] == {"letra": "E", "numero": 5}
    assert keys["numero_chave"]["numero"] == 5  # FERNANDO = 41 -> 5
    assert keys["sobrenome"]["numero"] == 5 and keys["sobrenome"]["nome"] == "Da Silva"  # 5 + 9 = 14 -> 5


def test_tabela_de_inclusao_do_exemplo():
    inc = nl.inclusion(NAME)
    assert inc["contagem"][1] == 4
    assert inc["ausentes"] == [2, 7, 8]  # números do carma do exemplo
    assert inc["ocultas"] == [1]  # aparece mais de três vezes


def test_planos_de_expressao_do_exemplo():
    result = nl.planes(nl.inclusion(NAME)["contagem"], GROUPS)
    assert result["totais"] == {"fisico": 6, "mental": 4, "emocional": 3, "intuitivo": 2}
    assert result["dominantes"] == ["fisico"]


def test_transito_de_letras_segue_o_valor_de_cada_letra():
    line = nl.letter_timeline("Francisco Alexandre Araujo Rocha", 1981)
    by_age = {a: t for t in line for a in range(t["inicio"], t["fim"] + 1)}
    assert (by_age[43]["letra"], by_age[43]["numero"]) == ("A", 1)  # fim de Francisco = 43 anos
    assert {by_age[a]["letra"] for a in (44, 45, 46)} == {"L"} and by_age[47]["letra"] == "E"
    assert line[0]["inicio"] == 0 and all(b["inicio"] == a["fim"] + 1 for a, b in zip(line, line[1:]))
    assert nl.current_letter(line, 45) is not None and nl.current_letter(line, 500) is None


def test_periodos_de_cada_nome_cobrem_a_vida_sem_lacunas():
    periods = nl.name_periods("Ana Maria da Lima Souza", 1990)
    assert [p["nome"] for p in periods] == ["Ana", "Maria", "da Lima", "Souza"]
    assert [(p["inicio"], p["fim"]) for p in periods] == [(0, 6), (7, 30), (31, 52), (53, 71)]
    assert [p["numero"] for p in periods] == [7, 6, 4, 1]
    timeline = nl.letter_timeline("Ana Maria da Lima Souza", 1990)
    assert periods[-1]["fim"] == timeline[-1]["fim"]
