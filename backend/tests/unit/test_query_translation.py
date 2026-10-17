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
