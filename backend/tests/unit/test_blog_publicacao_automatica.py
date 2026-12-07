"""Publicação automática do blog: só vai ao ar com o Jev conferindo todo parágrafo e com capa."""
from app.services import jev_service
from app.services.blog import pipeline

CONFERIDO = {"jev": "conferido", "inventa": 0}


def test_publica_sozinho_com_jev_conferindo_tudo_e_capa():
    assert pipeline.deve_publicar(auto=True, notes=CONFERIDO, image_id=7) is True


def test_nao_publica_sem_capa():
    assert pipeline.deve_publicar(auto=True, notes=CONFERIDO, image_id=None) is False


def test_nao_publica_quando_o_jev_nao_conferiu_nada():
    assert pipeline.deve_publicar(auto=True, notes={"jev": "não conferido", "inventa": 0}, image_id=7) is False


def test_nao_publica_fora_da_rodada_agendada():
    assert pipeline.deve_publicar(auto=False, notes=CONFERIDO, image_id=7) is False


def article(*paragrafos):
    return {"secoes": [{"titulo": "T", "paragrafos": list(paragrafos)}]}


def test_jev_fora_do_ar_nao_conta_como_conferido(monkeypatch):
    # o Jev não respondeu para o 2º parágrafo (timeout): isso não pode virar aprovação
    monkeypatch.setattr(jev_service, "enabled", lambda: True)
    monkeypatch.setattr(jev_service, "check_many", lambda items: [True, None])
    notes = pipeline._jev_notes(article("um parágrafo", "outro parágrafo"), "material")
    assert notes["jev"] != "conferido"
    assert pipeline.deve_publicar(auto=True, notes=notes, image_id=7) is False


def test_jev_aprova_todos_os_paragrafos_e_libera_a_publicacao(monkeypatch):
    monkeypatch.setattr(jev_service, "enabled", lambda: True)
    monkeypatch.setattr(jev_service, "check_many", lambda items: [True, True])
    notes = pipeline._jev_notes(article("um parágrafo", "outro parágrafo"), "material")
    assert notes["jev"] == "conferido" and notes["inventa"] == 0


def test_paragrafo_inventado_marca_suspeito_e_impede_publicacao(monkeypatch):
    monkeypatch.setattr(jev_service, "enabled", lambda: True)
    monkeypatch.setattr(jev_service, "check_many", lambda items: [True, False])
    notes = pipeline._jev_notes(article("um parágrafo", "outro parágrafo"), "material")
    assert notes["inventa"] == 1
    assert pipeline.deve_publicar(auto=True, notes=notes, image_id=7) is False
