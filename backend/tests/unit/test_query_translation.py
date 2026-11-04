from app.services.query_translation import to_english_query


def test_ascendente_em_signo():
    assert to_english_query("Ascendente em Aquário") == "Aquarius ascendant rising sign"


def test_casa_com_ordinal():
    assert to_english_query("o que significa a casa 10 no mapa astral") == "birth chart house tenth house"


def test_planetas_e_signos_sem_acento_nem_maiuscula():
    assert to_english_query("SOL em Gêmeos e lua em touro") == "Gemini Taurus Sun Moon"


def test_sem_termo_de_astrologia_devolve_none():
    assert to_english_query("bom dia, tudo bem?") is None


def test_texto_longo_mantem_nodos_e_signos_antes_dos_termos_genericos():
    texto = "Hierarquia: Sol, Lua, Mercúrio, Vênus, Marte, Saturno, Júpiter, Quíron, Netuno, Urano, Plutão. " * 3 + \
            "Nodo Norte em Touro e Nodo Sul em Escorpião"
    termos = to_english_query(texto).split()
    assert termos[:4] == ["north", "node", "south", "node"]
    assert "Taurus" in termos and "Scorpio" in termos
    assert len(termos) <= 20  # limite de termos (frases de 2 palavras contam como 2)


import pytest  # noqa: E402


@pytest.mark.parametrize("pergunta,esperado", [
    ("Qual é o meu número de expressão?", "expression number"),
    ("O que significa o número de destino?", "expression number"),
    ("Qual é o meu caminho do destino?", "life path"),
    ("O que revela a alma do meu mapa?", "soul urge"),
    ("Qual é o meu número de personalidade?", "personality number"),
    ("Como está o meu ano pessoal?", "personal year"),
    ("Quais são os pináculos da minha vida?", "pinnacles"),
    ("Quais são os desafios numerológicos?", "challenges"),
    ("O que é a dívida cármica?", "karmic debt"),
    ("Quais são as lições cármicas?", "karmic lessons"),
])
def test_glossario_de_numerologia(pergunta, esperado):
    assert esperado in to_english_query(pergunta)


def test_numerologia_tambem_faz_a_busca_em_ingles():
    from app.services.rag_service_fastembed import RAGServiceFastEmbed

    chamadas = []

    class Fake:
        def search(self, q, top_k, expand_query, category):
            chamadas.append((q, category))
            return [{"text": "expression", "source": "en.pdf", "page": 1, "score": 0.9}] if "expression" in q else []

    saida = RAGServiceFastEmbed._add_english_results(Fake(), "número de expressão", [], 12, "numerology")
    assert chamadas == [("expression number", "numerology")]
    assert saida[0]["source"] == "en.pdf"
