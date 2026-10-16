from app.services import daily_scoring as ds


def cyc(day=3, month=5, year=4):
    mk = lambda n: {"number": n, "reduced": n}
    return {"day": mk(day), "month": mk(month), "year": mk(year)}


SKY = {"moon_sign": "Leão", "void_of_course": {"active": False}, "mercury_retrograde": False}


def test_label_faixas():
    assert ds.label(0.6) == "Muito favorável"
    assert ds.label(0.0) == "Neutro"
    assert ds.label(-0.3) == "Cautela"
    assert ds.label(-0.9) == "Atenção"


def test_trigono_positivo_quadratura_negativa():
    t = ds.transit_effect({"planet": "Saturno", "aspect_type": "trígono", "natal_point": "Sol", "orb": 0})
    q = ds.transit_effect({"planet": "Saturno", "aspect_type": "quadratura", "natal_point": "Sol", "orb": 0})
    assert t["value"] > 0 > q["value"]


def test_orbe_enfraquece_aspecto():
    perto = ds.transit_effect({"planet": "Saturno", "aspect_type": "trígono", "natal_point": "Sol", "orb": 0.5})
    longe = ds.transit_effect({"planet": "Saturno", "aspect_type": "trígono", "natal_point": "Sol", "orb": 7})
    assert perto["value"] > longe["value"] > 0


def test_jupiter_suaviza_tensao():
    j = ds.transit_effect({"planet": "Júpiter", "aspect_type": "quadratura", "natal_point": "Sol", "orb": 0})
    s = ds.transit_effect({"planet": "Saturno", "aspect_type": "quadratura", "natal_point": "Sol", "orb": 0})
    assert abs(j["value"]) < abs(s["value"])


def test_aspecto_desconhecido_ignorado():
    assert ds.transit_effect({"planet": "Marte", "aspect_type": "quincúncio", "natal_point": "Sol"}) is None


def test_lua_fora_de_curso_reduz_dinheiro_e_trabalho():
    voc = dict(SKY, void_of_course={"active": True})
    base, _ = ds.sky_vector(SKY, [])
    com, _ = ds.sky_vector(voc, [])
    assert com["dinheiro"] < base["dinheiro"] and com["trabalho"] < base["trabalho"]


def test_mercurio_retrogrado_reduz_comunicacao():
    base, _ = ds.sky_vector(SKY, [])
    retro, _ = ds.sky_vector(dict(SKY, mercury_retrograde=True), [])
    assert retro["comunicacao"] < base["comunicacao"]


def test_numero_3_favorece_comunicacao():
    v = ds.number_vector(cyc(day=3, month=1, year=1))
    assert max(v, key=v.get) == "comunicacao"


def test_mestre_usa_base():
    assert ds.number_vector(cyc(day=11))["amor"] > 0  # 11 -> 2


def test_convergencia_planeta_ponte():
    transits = [{"planet": "Mercúrio", "aspect_type": "trígono", "natal_point": "Sol", "orb": 1}]
    out = ds.score_day(cyc(day=5), SKY, transits)
    assert any(c["theme"] == "energia" and "Mercúrio" in c["why"] for c in out["convergences"])


def test_convergencia_pelo_regente_da_lua():
    out = ds.score_day(cyc(day=1), SKY, [])  # dia 1 = Sol, Lua em Leão regida pelo Sol
    assert out["convergences"]


def test_tensao_numero_pede_acao_ceu_pede_cautela():
    voc = dict(SKY, moon_sign="Câncer", void_of_course={"active": True})
    out = ds.score_day(cyc(day=8, month=8, year=8), voc, [])
    assert any(t["theme"] == "dinheiro" for t in out["tensions"])


def test_temas_limitados_e_completos():
    out = ds.score_day(cyc(), SKY, [])
    assert set(out["themes"]) == set(ds.THEMES)
    assert all(-1 <= v <= 1 for v in out["themes"].values())
