"""Blog: seleção sem repetição, travas do redator, feeds e agendador (funções puras, sem banco)."""
from datetime import datetime, timedelta, timezone
import json

from app.services.blog import feeds, selection, writer
from app.services.blog.feeds import FeedItem, Source
from app.services.scheduler import due_jobs

NOW = datetime(2026, 10, 19, 12, 0, tzinfo=timezone.utc)
SRC = Source("earthsky", "EarthSky", "US", "en", "https://x/feed", 1.0, needs_filter=True)
SRC_BR = Source("cnn", "CNN Brasil", "BR", "pt", "https://y/feed", 1.0, needs_filter=True)


def item(title, link="https://x/a", excerpt="Eclipse e lua cheia no céu", days=1):
    return FeedItem(title, link, excerpt, NOW - timedelta(days=days))


def test_parse_rss_e_atom_sem_entidades_externas():
    rss = b"""<?xml version="1.0"?><rss><channel><item><title>Lua cheia</title><link>https://x/1</link>
    <description>&lt;p&gt;Texto&lt;/p&gt;</description><pubDate>Mon, 19 Oct 2026 10:00:00 +0000</pubDate></item></channel></rss>"""
    got = feeds.parse_feed(rss)
    assert got[0].title == "Lua cheia" and got[0].excerpt == "Texto" and got[0].published.year == 2026
    evil = b'<?xml version="1.0"?><!DOCTYPE r [<!ENTITY e SYSTEM "file:///etc/passwd">]><rss><channel><item><title>&e;</title><link>https://x/2</link></item></channel></rss>'
    assert all("root:" not in i.title for i in feeds.parse_feed(evil))


def test_rank_descarta_link_usado_titulo_parecido_e_materia_antiga():
    per = [(SRC, [item("Eclipse lunar total visível esta semana", "https://x/1"),
                  item("Eclipse lunar total visível nesta semana no Brasil", "https://x/2"),
                  item("Lua cheia de outubro e seus significados", "https://x/3?utm_source=a"),
                  item("Chuva de meteoros antiga", "https://x/4", days=40)])]
    out = selection.rank(per, ["https://x/3"], ["Eclipse lunar total visível esta semana"], NOW)
    assert out == []  # 1 e 2 parecem o título já usado; 3 já foi usado (utm ignorado); 4 é antiga
    out = selection.rank(per, [], [], NOW)
    assert [c.item.link for c in out][:1] and "https://x/4" not in [c.item.link for c in out]


def test_feed_geral_exige_palavras_chave_e_negativas_zeram():
    geral = Source("cnn", "CNN", "BR", "pt", "https://y", 1.0, True)
    assert selection.score_item(item("Prefeitura anuncia obras", excerpt="trânsito"), geral) == 0
    assert selection.score_item(item("Lua cheia e eclipse", excerpt="astrologia"), geral) > 0
    assert selection.score_item(item("Guerra e eclipse", excerpt="lua cheia"), geral) == 0


def test_choose_uma_por_fonte_e_mistura_paises():
    c = lambda s, t, p: selection.Candidate(s, item(t, f"https://z/{t}"), p)
    cands = [c(SRC, "Eclipse solar parcial hoje", 9), c(SRC, "Planeta Marte brilha forte", 8),
             c(SRC, "Saturno e seus anéis visíveis", 7), c(SRC_BR, "Signo de Libra e a Lua nova", 3)]
    chosen = selection.choose(cands, 2)
    assert {x.source.id for x in chosen} == {"earthsky", "cnn"}


def good_article(**over):
    para = ("Você pode observar esse movimento a olho nu em noites sem nuvens e conferir a posição no calendário do CosmoAstral. "
            "A astrologia costuma associar essa fase a revisão de planos e a conversas mais honestas, sempre como símbolo.")
    a = {"relevante": True, "motivo": "", "area": "geral", "titulo": "Lua cheia de outubro: o que observar no céu",
         "descricao": "Entenda a Lua cheia de outubro, quando observar e como a astrologia costuma interpretar essa fase do ciclo lunar.",
         "resumo": "A Lua cheia ocorre perto do fim do mês e pode ser vista logo depois do pôr do sol.",
         "alt_imagem": "Lua cheia sobre uma paisagem de montanhas com céu azul-escuro e poucas nuvens",
         "cena_imagem": "A bright full moon rising over a quiet mountain lake at dusk, soft clouds, deep blue sky",
         "secoes": [{"titulo": f"Seção {i}" if i < 4 else "Na prática", "paragrafos": [para] * 4, "lista": []} for i in range(1, 5)]}
    a.update(over)
    return a


def test_artigo_bom_passa_nas_travas():
    assert writer.validate(good_article(), "TEMA", "material qualquer") == []


def test_travas_barram_curto_cliche_fatalismo_numero_e_copia():
    errs = writer.validate(good_article(secoes=good_article()["secoes"][:2]), "TEMA", "m")
    assert any("palavras" in e for e in errs) and any("seções" in e for e in errs)
    sec = good_article()["secoes"]
    sec[0]["paragrafos"][0] += " Nos dias de hoje isso é fundamental e vai trazer acidente e uma cura em 2031."
    errs = " | ".join(writer.validate(good_article(secoes=sec), "TEMA", "material sem datas"))
    assert "clichês" in errs and "fatalista" in errs and "revisão humana" in errs and "2031" in errs
    original = "a lua cheia aparece logo depois do pôr do sol e pode ser vista em noites sem nuvens por todo o país"
    sec2 = good_article()["secoes"]
    sec2[0]["paragrafos"][0] = "Ela aparece logo depois do pôr do sol e pode ser vista em noites sem nuvens por todo o país hoje."
    assert any("copiado" in e for e in writer.validate(good_article(secoes=sec2), "CURADORIA", "m", original))


def test_write_article_tenta_de_novo_com_o_motivo_e_descarta_irrelevante():
    calls = []

    def gen(**kw):
        calls.append(kw["user_prompt"])
        return json.dumps(good_article(titulo="x") if len(calls) == 1 else good_article())

    res = writer.write_article("TEMA", "material", gen, "estilo")
    assert res["ok"] and len(calls) == 2 and "rejeitada" in calls[1]
    nope = writer.write_article("TEMA", "m", lambda **k: json.dumps({"relevante": False, "motivo": "fofoca"}), "e")
    assert not nope["ok"] and "fofoca" in nope["reason"]
    assert not writer.write_article("TEMA", "m", lambda **k: "sem json", "e")["ok"]


def test_area_e_secao_na_pratica_sao_obrigatorias_e_viram_categoria():
    errs = writer.validate(good_article(area="astro"), "TEMA", "m")
    assert any("area" in e for e in errs)
    sec = good_article()["secoes"]
    sec[-1]["titulo"] = "Conclusão"
    assert any("Na prática" in e for e in writer.validate(good_article(secoes=sec), "TEMA", "m"))
    assert writer.category_for("TEMA", "saude") == "Saúde e bem-estar"
    assert writer.category_for("TEMA", "geral") == "Guias"


def test_slugify():
    assert writer.slugify("Lua cheia: o que observar?") == "lua-cheia-o-que-observar"


def test_agendador_roda_uma_vez_por_dia_e_o_robo_so_na_segunda():
    seg_cedo = datetime(2026, 10, 19, 9, 0, tzinfo=timezone.utc)
    seg = datetime(2026, 10, 19, 10, 5, tzinfo=timezone.utc)
    ter = datetime(2026, 10, 20, 10, 5, tzinfo=timezone.utc)
    assert due_jobs(seg_cedo, {}) == []
    assert due_jobs(seg, {}) == ["daily_email", "daily_push", "horoscope", "blog_round"]
    assert due_jobs(seg, {"daily_email": "2026-10-19", "daily_push": "2026-10-19", "horoscope": "2026-10-19", "blog_round": "2026-10-19"}) == []
    assert due_jobs(ter, {}) == ["daily_email", "daily_push", "horoscope"]


def test_descricao_fora_do_limite_e_refeita_com_frases_inteiras():
    a = {"descricao": "Curta demais.", "resumo": "A Lua cheia aparece depois do pôr do sol e pode ser vista a olho nu. "
         "Ela muda de signo a cada dois dias e meio, e isso não depende da fase. Terceira frase que não precisa entrar."}
    writer.fix_description(a)
    assert 100 <= len(a["descricao"]) <= 160 and a["descricao"].endswith(".") and "..." not in a["descricao"]
    longa = {"descricao": "Frase um bem longa que explica o assunto com calma para quem lê. " + "Mais uma frase comprida demais " * 6, "resumo": ""}
    writer.fix_description(longa)
    assert len(longa["descricao"]) <= 160
