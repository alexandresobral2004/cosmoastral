"""Salvaguardas da interpretação por IA: só vale o que cita fonte válida. Gerador falso, sem chamar IA."""
from datetime import date, datetime

from app.services import numerology_ai as ai
from app.services import numerology_report as nr

BIRTH = datetime(1990, 3, 5)


def _report():
    return nr.build_report("Ana Maria Lima", BIRTH, today=date(2026, 10, 15))


def _good_text(sources):
    ids = [s["id"] for s in sources]
    parts = []
    for i, heading in enumerate(ai.EXPECTED_HEADINGS):
        parts.append(f"## {heading}\n\nTexto da seção {i} apoiado na obra. [{ids[i]}]\n\nOutro parágrafo da seção. [{ids[i + 1]}][{ids[i + 2]}]")
    return "\n\n".join(parts)


def test_fontes_numeradas_sem_repeticao_e_sem_texto_do_sistema():
    report = _report()
    sources = ai.build_sources(report)
    assert sources[0]["id"] == "F1" and len({s["texto"] for s in sources}) == len(sources)
    system_texts = [b["texto"] for s in report["secoes"] for i in s["itens"] for b in i["blocos"] if b["tipo"] == "sistema"]
    assert not any(s["texto"] in system_texts for s in sources)
    assert all(s["citacao"] for s in sources)


def test_prompt_traz_regras_dados_e_so_fontes_do_relatorio():
    report = _report()
    sources = ai.build_sources(report)
    prompt = ai.build_user_prompt(report, sources)
    assert "SOMENTE o material numerado" in ai.SYSTEM_PROMPT
    assert "Caminho do Destino 9" in prompt and "[F1]" in prompt
    como_ler = next(s for s in report["secoes"] if s["id"] == "como_ler")["itens"][0]["blocos"][0]["texto"]
    assert como_ler not in prompt


def test_validate_troca_marcadores_por_citacao_e_descarta_o_resto():
    sources = ai.build_sources(_report())
    text = (
        "## Quem você é\n\n"
        "Parágrafo com fonte. [F1]\n\n"
        "Parágrafo sem fonte nenhuma.\n\n"
        "Parágrafo com fonte inexistente. [F9999]\n\n"
        "Você terá um câncer no futuro. [F2]\n\n"
        "Dois apoios juntos. [F1][F2]"
    )
    out, dropped = ai.validate(text, sources)
    assert dropped == 3
    assert "[F" not in out and "Parágrafo sem fonte" not in out and "câncer" not in out
    assert f"({sources[0]['citacao']})" in out
    assert sources[0]["citacao"] in out


def test_interpret_devolve_texto_validado_e_lista_so_fontes_usadas():
    report = _report()
    sources = ai.build_sources(report)
    calls = {}

    def fake_generate(**kwargs):
        calls.update(kwargs)
        return _good_text(sources)

    result = ai.interpret(report, fake_generate)
    assert calls["temperature"] <= 0.3
    assert all(h in result["interpretacao"] for h in ai.EXPECTED_HEADINGS)
    assert result["descartados"] == 0 and result["verificado_por_jev"] is False
    assert {f["id"] for f in result["fontes"]} <= {s["id"] for s in sources}
    assert "[F" not in result["interpretacao"]


def test_interpret_recusa_resposta_sem_fonte():
    report = _report()

    def sem_fonte(**kwargs):
        return "\n\n".join(f"## {h}\n\nTexto solto sem nenhuma fonte." for h in ai.EXPECTED_HEADINGS)

    try:
        ai.interpret(report, sem_fonte)
    except ValueError:
        return
    raise AssertionError("deveria recusar interpretação sem fonte")


def test_paragrafo_colado_ao_titulo_tambem_e_validado():
    sources = ai.build_sources(_report())
    text = "## Quem você é\nParágrafo colado sem fonte.\n\n## Outra\nColado com fonte. [F1]"
    out, dropped = ai.validate(text, sources)
    assert dropped == 1 and "colado sem fonte" not in out.lower()
    assert "## Outra" in out and "[F1]" not in out and sources[0]["citacao"] in out


def test_prompt_exige_linguagem_neutra_de_genero():
    assert "não sabe o gênero" in ai.SYSTEM_PROMPT and "nunca flexione" in ai.SYSTEM_PROMPT


def test_neutraliza_formulas_que_presumem_genero():
    assert ai.neutralize("Além disso, mantenha-se atenta às suas tendências.") == "Além disso, dê atenção às suas tendências."
    assert ai.neutralize("Fique atento ao seu ritmo.") == "Dê atenção ao seu ritmo."
    assert ai.neutralize("Você tem facilidade para unir.") == "Você tem facilidade para unir."


def test_jev_descarta_paragrafo_que_inventa_e_recebe_so_as_fontes_citadas():
    report = _report()
    sources = ai.build_sources(report)
    raw = _good_text(sources)
    seen = []

    def jev(items):
        seen.extend(items)
        return ["Outro parágrafo" not in par for par, _, _ in items]

    # a seção final reprovada pelo Jev perde o parágrafo; sobra conteúdo suficiente
    result = ai.interpret(report, lambda **_: raw, jev)
    assert result["descartados"] == 6
    assert "Outro parágrafo" not in result["interpretacao"]
    par, fontes, fatos = seen[0]
    assert "Caminho do Destino" in fatos and result["verificado_por_jev"] is True
    assert fontes == [sources[0]["texto"]]


def test_sem_jev_nada_muda():
    report = _report()
    sources = ai.build_sources(report)
    result = ai.interpret(report, lambda **_: _good_text(sources))
    assert result["descartados"] == 0 and result["verificado_por_jev"] is False


def test_jev_sem_chave_aprova_tudo(monkeypatch):
    from app.services import jev_service
    monkeypatch.setattr(jev_service.settings, "TYPESAFE_API_KEY", "")
    assert jev_service.check_many([("x", ["y"], "")]) == [None]
