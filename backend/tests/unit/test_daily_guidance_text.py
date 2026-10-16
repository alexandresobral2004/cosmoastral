import json

from app.services import daily_guidance_text as gt
from app.services import daily_scoring as ds


def payload(day=3, voc=False, sky_extra=None):
    mk = lambda n: {"number": n, "reduced": n}
    cycles = {"day": mk(day), "month": mk(5), "year": mk(4)}
    sky = {"moon_sign": "Leão", "void_of_course": {"active": voc, "ends_at": "16:30"},
           "mercury_retrograde": False}
    out = ds.score_day(cycles, sky, [])
    out.update({"personal": {"day": day, "month": 5, "year": 4}, "sky": sky})
    return out


def test_fallback_sempre_tem_clima_e_acoes():
    t = gt.fallback_text(payload())
    assert t["clima"] and t["acoes"] and t["gerado_por"] == "modelo"


def test_fallback_alerta_lua_fora_de_curso():
    t = gt.fallback_text(payload(voc=True))
    assert any("fora de curso" in a["texto"] for a in t["acoes"])


def test_fallback_sem_fatalismo():
    t = gt.fallback_text(payload(day=8, voc=True))
    assert not gt.FATALIST.search(t["clima"] + " ".join(a["texto"] for a in t["acoes"]))


def test_valida_aceita_texto_bom():
    ok = {"clima": "Dia bom para conversar.", "acoes": [{"tipo": "fazer", "texto": "Escreva a mensagem."}]}
    assert gt.validate_ai_text(ok, payload())["clima"].startswith("Dia")


def test_valida_barra_fatalismo():
    bad = {"clima": "Hoje será um dia ruim.", "acoes": [{"tipo": "fazer", "texto": "Fique em casa."}]}
    assert gt.validate_ai_text(bad, payload()) is None


def test_valida_barra_astro_fora_do_json():
    bad = {"clima": "Saturno pesa sobre você.", "acoes": [{"tipo": "fazer", "texto": "Descanse."}]}
    assert gt.validate_ai_text(bad, payload()) is None


def test_valida_barra_formato_errado():
    assert gt.validate_ai_text({"clima": "x", "acoes": [{"tipo": "outro", "texto": "y"}]}, payload()) is None
    assert gt.validate_ai_text({"clima": "x", "acoes": []}, payload()) is None
    assert gt.validate_ai_text("texto", payload()) is None


def test_ai_text_usa_ia_quando_valida_e_cai_no_modelo_quando_nao():
    good = json.dumps({"clima": "Dia leve.", "acoes": [{"tipo": "fazer", "texto": "Caminhe."}]})
    assert gt.ai_text(payload(), lambda **k: good)["gerado_por"] == "ia"
    assert gt.ai_text(payload(), lambda **k: "não é json") is None

    def boom(**k):
        raise RuntimeError("falhou")
    assert gt.ai_text(payload(), boom) is None


def test_jev_reprova_e_cai_no_modelo_ou_aprova_e_marca():
    good = json.dumps({"clima": "Dia leve.", "acoes": [{"tipo": "fazer", "texto": "Caminhe."}]})
    assert gt.ai_text(payload(), lambda **k: good, verify=lambda t, d: False) is None
    ok = gt.ai_text(payload(), lambda **k: good, verify=lambda t, d: True)
    assert ok["verificado_por_jev"] is True
    sem = gt.ai_text(payload(), lambda **k: good, verify=lambda t, d: None)
    assert sem["gerado_por"] == "ia" and sem["verificado_por_jev"] is False
