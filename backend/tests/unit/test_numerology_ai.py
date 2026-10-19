"""Salvaguardas da história do mapa por IA: só vale o que cita fonte válida. Gerador falso, sem chamar IA."""
import re
from datetime import date, datetime

from app.services import numerology_ai as ai
from app.services import numerology_report as nr

BIRTH = datetime(1990, 3, 5)


def _report():
    return nr.build_report("Ana Maria Lima", BIRTH, today=date(2026, 10, 15))


def test_fontes_numeradas_sem_repeticao_e_sem_texto_do_sistema():
    report = _report()
    sources = ai.build_sources(report)
    assert sources[0]["id"] == "F1" and len({s["texto"] for s in sources}) == len(sources)
    system_texts = [b["texto"] for s in report["secoes"] for i in s["itens"] for b in i["blocos"] if b["tipo"] == "sistema"]
    assert not any(s["texto"] in system_texts for s in sources)
    assert all(s["citacao"] for s in sources)


def test_validate_tira_os_marcadores_sem_citar_a_obra_e_descarta_o_resto():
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
    assert sources[0]["citacao"] not in out and "(" not in out  # o usuário não vê obra nem página
    assert "Parágrafo com fonte." in out and "Dois apoios juntos." in out


def test_paragrafo_colado_ao_titulo_tambem_e_validado():
    sources = ai.build_sources(_report())
    text = "## Quem você é\nParágrafo colado sem fonte.\n\n## Outra\nColado com fonte. [F1]"
    out, dropped = ai.validate(text, sources)
    assert dropped == 1 and "colado sem fonte" not in out.lower()
    assert "## Outra" in out and "[F1]" not in out and "Colado com fonte." in out and sources[0]["citacao"] not in out


def test_neutraliza_formulas_que_presumem_genero():
    assert ai.neutralize("Além disso, mantenha-se atenta às suas tendências.") == "Além disso, dê atenção às suas tendências."
    assert ai.neutralize("Fique atento ao seu ritmo.") == "Dê atenção ao seu ritmo."
    assert ai.neutralize("Esteja aberto às oportunidades.") == "Dê abertura às oportunidades."
    assert ai.neutralize("Isso pode afastá-lo do mundo e ajudá-la a seguir.") == "Isso pode afastar você do mundo e ajudar você a seguir."
    assert ai.neutralize("Você tem facilidade para unir.") == "Você tem facilidade para unir."


def test_jev_sem_chave_aprova_tudo(monkeypatch):
    from app.services import jev_service
    monkeypatch.setattr(jev_service.settings, "TYPESAFE_API_KEY", "")
    assert jev_service.check_many([("x", ["y"], "")]) == [None]


def _gen(report, calls):
    """Gerador falso: devolve dois parágrafos citando as duas primeiras fontes que aparecem no prompt."""
    def generate(**kwargs):
        calls.append(kwargs)
        ids = re.findall(r"^\[(F\d+)\]", kwargs["user_prompt"], re.M)[:2]
        return f"Primeiro parágrafo da parte. [{ids[0]}]\n\nSegundo parágrafo da parte. [{ids[-1]}]"
    return generate


def test_cada_parte_tem_seu_prompt_com_so_as_suas_fontes():
    report = _report()
    calls = []
    changed, error = ai.refresh(report, {}, _gen(report, calls))
    assert error is None and list(changed) == [p.id for p in ai.PARTS]
    assert len(calls) == len(ai.PARTS)
    assert all("nunca flexione" in c["system_prompt"] and c["max_tokens"] <= 1500 for c in calls)
    # a tarefa de cada parte aparece só no prompt dela
    for part, call in zip(ai.PARTS, calls):
        assert part.tarefa in call["user_prompt"]
        assert sum(p.tarefa in call["user_prompt"] for p in ai.PARTS) == 1
    # as partes seguintes recebem o que já foi escrito, para não repetir
    assert "JÁ ESCRITO" not in calls[0]["user_prompt"]
    assert "Primeiro parágrafo da parte" in calls[1]["user_prompt"]
    # as fontes do prompt do passado são só as da seção "passado"
    sources = ai.build_sources(report)
    ids_passado = {s["id"] for s in sources if s["secao"] == "passado"}
    ids_no_prompt = set(re.findall(r"^\[(F\d+)\]", calls[1]["user_prompt"], re.M))
    assert ids_no_prompt == ids_passado
    assert all("[F" not in c["texto"] for c in changed.values())


def test_o_fecho_usa_so_fontes_ja_citadas_nas_outras_partes():
    report = _report()
    calls = []
    changed, _ = ai.refresh(report, {}, _gen(report, calls))
    cited = {k for p in ai.PARTS[:-1] for k in changed[p.id]["fontes_chaves"]}
    ids = set(re.findall(r"^\[(F\d+)\]", calls[-1]["user_prompt"], re.M))
    in_last = {s["chave"] for s in ai.build_sources(report) if s["id"] in ids}
    assert in_last and in_last == cited


def test_partes_salvas_nao_sao_geradas_de_novo():
    report = _report()
    calls = []
    saved, _ = ai.refresh(report, {}, _gen(report, calls))
    calls.clear()
    changed, error = ai.refresh(report, saved, _gen(report, calls))
    assert changed == {} and calls == [] and error is None


def test_atualizacao_reescreve_so_o_que_mudou():
    report = _report()
    saved, _ = ai.refresh(report, {}, _gen(report, []))
    # um ano depois: mudam idade, ciclo atual e ano pessoal, mas o retrato (sem idade) continua valendo
    later = nr.build_report("Ana Maria Lima", BIRTH, today=date(2028, 10, 15))
    calls = []
    changed, _ = ai.refresh(later, saved, _gen(later, calls))
    assert "retrato" not in changed
    assert {"presente", "fio"} <= set(changed)
    assert len(calls) == len(changed)


def test_parte_sem_fonte_suficiente_para_a_cadeia_e_guarda_o_que_ja_foi_escrito():
    report = _report()
    n = {"i": 0}

    def generate(**kwargs):
        n["i"] += 1
        return "Texto solto sem fonte.\n\nOutro solto." if n["i"] in (2, 3, 4) else "Com fonte. [F1]\n\nOutra com fonte. [F1]"

    changed, error = ai.refresh(report, {}, generate)
    assert list(changed) == ["retrato"] and "Passado" not in (error or "") and "O que você já viveu" in error


def test_jev_descarta_paragrafo_que_inventa_e_recebe_fontes_e_dados_do_mapa():
    report = _report()
    seen = []

    def jev(items):
        seen.extend(items)
        return ["Segundo" not in par for par, _, _ in items]

    def generate(**kwargs):
        return "Primeiro. [F1]\n\nSegundo. [F1]\n\nTerceiro. [F1]"

    part = ai.PARTS[0]
    sources = [s for s in ai.build_sources(report) if s["secao"] in part.fontes]
    result = ai.write_part(part, report, sources, [], generate, jev)
    assert result["descartados"] == 1 and "Segundo" not in result["texto"]
    par, fontes, fatos = seen[0]
    assert fontes == [sources[0]["texto"]] and "Caminho do Destino" in fatos
    assert result["verificado_por_jev"] is True


def test_sem_jev_nada_muda():
    report = _report()
    part = ai.PARTS[0]
    sources = [s for s in ai.build_sources(report) if s["secao"] in part.fontes]
    result = ai.write_part(part, report, sources, [], lambda **_: "A. [F1]\n\nB. [F1]")
    assert result["descartados"] == 0 and result["verificado_por_jev"] is False


def test_texto_ja_escrito_vai_sem_citacoes_entre_parenteses():
    part = ai.PARTS[1]
    prompt = ai.build_user_prompt(part, "dados", [], [("Quem você é", "Você busca liberdade (Machado, pp. 39-40).")])
    assert "Você busca liberdade." in prompt and "Machado" not in prompt


def test_cada_parte_da_historia_diz_o_que_veio_mostrar_e_o_fecho_nao_reconta():
    assert all(len(p.proposito) > 30 for p in ai.PARTS)
    fio = ai.PARTS[-1]
    assert "sem recontar" in fio.tarefa and "Não repita" in fio.tarefa
    # a frase da tela não entra no prompt nem no hash
    assert all(p.proposito not in p.tarefa for p in ai.PARTS)


def test_uma_geracao_ruim_nao_derruba_a_parte_mas_duas_sim():
    report = _report()
    part = ai.PARTS[0]
    sources = [s for s in ai.build_sources(report) if s["secao"] in part.fontes]
    answers = iter(["Sem fonte.\n\nOutra sem fonte.", "Ainda sem.\n\nSem fonte.", "Com fonte. [F1]\n\nOutra com fonte. [F1]"])
    result = ai.write_part(part, report, sources, [], lambda **_: next(answers))
    assert result["texto"].count("Woodward") == 0 and "Com fonte." in result["texto"]
    try:
        ai.write_part(part, report, sources, [], lambda **_: "Sem fonte.\n\nOutra sem fonte.")
    except ValueError:
        return
    raise AssertionError("duas gerações sem fonte devem falhar")


def test_cada_parte_ve_so_as_partes_anteriores_mesmo_com_posteriores_velhas():
    report = _report()
    saved, _ = ai.refresh(report, {}, _gen(report, []))
    stale = {k: {**v, "input_hash": "velho"} for k, v in saved.items()}
    calls = []
    ai.refresh(report, stale, _gen(report, calls))
    presente = next(c["user_prompt"] for c, p in zip(calls, ai.PARTS) if p.id == "presente")
    assert "O fio da sua história" not in presente and "O que você vive agora" not in presente.split("TAREFA")[0]
    assert "O que você já viveu" in presente


def test_reserva_escreve_so_a_ultima_tentativa():
    report = _report()
    part = ai.PARTS[0]
    sources = [s for s in ai.build_sources(report) if s["secao"] in part.fontes]
    modelos = []

    def generate(**kwargs):
        modelos.append(kwargs.get("model"))
        return "Com fonte. [F1]\n\nOutra com fonte. [F1]" if kwargs.get("model") == "reserva" else "Sem fonte.\n\nSem fonte."

    result = ai.write_part(part, report, sources, [], generate, reserve_model="reserva")
    assert modelos == [None, None, "reserva"]
    assert "Com fonte." in result["texto"]


def test_sem_reserva_nenhuma_tentativa_leva_modelo():
    report = _report()
    part = ai.PARTS[0]
    sources = [s for s in ai.build_sources(report) if s["secao"] in part.fontes]
    modelos = []
    ai.write_part(part, report, sources, [], lambda **k: (modelos.append("model" in k), "A. [F1]\n\nB. [F1]")[1])
    assert modelos == [False]
