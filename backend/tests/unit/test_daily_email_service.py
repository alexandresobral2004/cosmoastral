import pytest

pytest.importorskip("pydantic_settings")

from app.services import daily_email_service as des  # noqa: E402

G = {
    "date": "2026-10-16",
    "personal": {"year": 4, "month": 5, "day": 3},
    "sky": {"void_of_course": {"active": True, "ends_at": "16:30"}},
    "texto": {"clima": "Dia bom <b>para</b> conversar.",
              "acoes": [{"tipo": "fazer", "texto": "Escreva."}, {"tipo": "evitar", "texto": "Adie compras."}]},
}


def test_token_valido_so_para_o_proprio_usuario():
    t = des.unsubscribe_token(7)
    assert des.valid_unsubscribe_token(7, t)
    assert not des.valid_unsubscribe_token(8, t)
    assert not des.valid_unsubscribe_token(7, "x" * 64)
    assert not des.valid_unsubscribe_token(7, "")


def test_url_de_descadastro_leva_usuario_e_token():
    url = des.unsubscribe_url(7)
    assert "u=7" in url and des.unsubscribe_token(7) in url and "/email/unsubscribe" in url


def test_email_tem_conteudo_aviso_e_descadastro():
    subject, html = des.build_email("Ana", G, "https://x/unsub?u=1&t=2")
    assert subject == des.SUBJECT
    assert "Bom dia, Ana" in html and "dia pessoal 3" in html
    assert "Lua fora de curso até 16:30" in html
    assert "Parar de receber" in html and "https://x/unsub?u=1&amp;t=2" in html


def test_email_escapa_html_de_nome_e_texto():
    _, html = des.build_email("<script>alert(1)</script>", G, "u")
    assert "<script>" not in html and "&lt;script&gt;" in html
    assert "<b>para</b>" not in html and "&lt;b&gt;para&lt;/b&gt;" in html


def test_email_sem_nome_e_sem_lua_fora_de_curso():
    g = dict(G, sky={"void_of_course": {"active": False, "ends_at": None}})
    _, html = des.build_email(None, g, "u")
    assert "Bom dia!" in html and "fora de curso" not in html
