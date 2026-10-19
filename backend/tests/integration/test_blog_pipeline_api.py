"""Blog de ponta a ponta: rodada do robô (IA falsa) -> rascunhos -> admin aprova -> público lê."""
from datetime import datetime, timedelta, timezone
import io
import json

import pytest

pytest.importorskip("fastapi")

from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402

from app.api.auth import create_access_token  # noqa: E402
from app.core.config import settings  # noqa: E402
from app.core.database import Base, SessionLocal, engine, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models.database import BlogArticle, BlogImage, BlogRun, User  # noqa: E402
from app.services.blog import images, pipeline  # noqa: E402
from app.services.blog.feeds import FeedItem, Source  # noqa: E402
from tests.unit.test_blog_selection_writer import good_article  # noqa: E402

NOW = datetime(2026, 10, 19, 12, 0, tzinfo=timezone.utc)  # segunda-feira


def png_bytes():
    out = io.BytesIO()
    Image.new("RGB", (1536, 1024), (20, 30, 90)).save(out, "PNG")
    return out.getvalue()


def fake_cover(prompt):
    assert "NO text" in prompt
    return images.to_webp(png_bytes())


class FakeAI:
    """Devolve um artigo válido com título diferente a cada chamada."""
    def __init__(self):
        self.n = 0

    def __call__(self, **kw):
        self.n += 1
        return json.dumps(good_article(titulo=f"Artigo número {self.n} sobre o céu da semana"))


@pytest.fixture()
def db(monkeypatch):
    Base.metadata.create_all(bind=engine)
    session = SessionLocal()
    for t in (BlogArticle, BlogImage, BlogRun):
        session.query(t).delete()
    session.commit()
    app.dependency_overrides[get_db] = lambda: session
    monkeypatch.setattr("app.services.blog.topics.sky_week_material", lambda now: "Lua cheia em Touro em 26/10/2026.")
    yield session
    app.dependency_overrides.pop(get_db, None)
    session.close()


def source_feed(link="https://earthsky.org/a"):
    src = Source("earthsky", "EarthSky", "US", "en", "x", 1.0, False)
    return lambda s: [FeedItem("Full moon and eclipse this week", link, "A full moon and an eclipse",
                               NOW - timedelta(days=1))] if s.id == "earthsky" else []


def run(db, ai=None, **kw):
    return pipeline.run_round(db, ai or FakeAI(), trigger=kw.pop("trigger", "manual"), now=NOW, curation_count=1,
                              fetch_source=kw.pop("fetch_source", source_feed()),
                              fetch_text=lambda url: "A full moon and an eclipse will be visible this week from many places.",
                              cover=fake_cover, **kw)


def test_rodada_cria_tres_rascunhos_com_capa_e_nao_publica_nada(db):
    res = run(db)
    assert len(res["created"]) == 3, res
    rows = db.query(BlogArticle).all()
    assert {r.kind for r in rows} == {"CEU_SEMANA", "TEMA", "CURADORIA"}
    assert all(r.status == "RASCUNHO" and r.image_id for r in rows)
    cur = next(r for r in rows if r.kind == "CURADORIA")
    assert cur.origin["veiculo"] == "EarthSky" and cur.sources[0]["url"] == "https://earthsky.org/a"


def test_segunda_rodada_nao_repete_materia_nem_tema(db):
    run(db)
    run(db)
    rows = db.query(BlogArticle).all()
    assert len([r for r in rows if r.kind == "CURADORIA"]) == 1  # mesma matéria: não repete
    assert len([r for r in rows if r.kind == "CEU_SEMANA"]) == 1  # mesma semana
    assert len({r.topic_key for r in rows if r.kind == "TEMA"}) == len([r for r in rows if r.kind == "TEMA"]) == 2


def test_agendada_pula_se_ja_rodou_e_capas_alternam_estilo(db):
    run(db, trigger="agendada")
    assert "skipped" in run(db, trigger="agendada")
    hashes = [i.prompt_hash[:16] for i in db.query(BlogImage).order_by(BlogImage.id).all()]
    assert len(set(hashes)) == len(hashes)  # nenhuma capa repete o estilo da anterior


def test_material_ruim_vira_descarte_registrado_e_nao_rascunho(db):
    bad = lambda **kw: json.dumps(good_article(titulo="x"))  # título curto: reprovado nas travas
    res = run(db, ai=bad)
    assert res["created"] == [] and len(res["discarded"]) == 3
    assert db.query(BlogArticle).count() == 0


def auth(db, email):
    user = db.query(User).filter_by(email=email).first() or User(email=email, name="a", is_active=True, email_verified=True)
    db.add(user)
    db.commit()
    return {"Authorization": f"Bearer {create_access_token({'sub': user.email})}"}


def test_admin_aprova_e_so_entao_o_publico_e_a_imagem_aparecem(db, monkeypatch):
    run(db)
    client = TestClient(app)
    art = db.query(BlogArticle).filter_by(kind="TEMA").first()
    monkeypatch.setattr(settings, "ADMIN_EMAILS", "boss@example.com")

    assert client.get("/api/public/blog").json()["articles"] == []
    assert client.get(f"/api/public/blog/{art.slug}").status_code == 404
    assert client.get(f"/api/public/blog/img/{art.image_id}").status_code == 404  # rascunho não vaza pela imagem
    assert client.post(f"/api/admin/blog/{art.id}/publish").status_code == 401
    assert client.get("/api/admin/blog", headers=auth(db, "leitor@example.com")).status_code == 403

    admin = auth(db, "boss@example.com")
    assert len(client.get("/api/admin/blog", headers=admin).json()["articles"]) == 3
    assert client.post(f"/api/admin/blog/{art.id}/publish", headers=admin).json()["status"] == "PUBLICADO"

    assert [a["slug"] for a in client.get("/api/public/blog").json()["articles"]] == [art.slug]
    assert client.get(f"/api/public/blog/{art.slug}").json()["sections"]
    img = client.get(f"/api/public/blog/img/{art.image_id}")
    assert img.status_code == 200 and img.headers["content-type"] == "image/webp"
    assert "immutable" in img.headers["cache-control"]
    assert client.get(f"/api/public/blog/img/{art.image_id}?w=480").status_code == 200

    assert client.post(f"/api/admin/blog/{art.id}/unpublish", headers=admin).json()["status"] == "DESPUBLICADO"
    assert client.get(f"/api/public/blog/{art.slug}").status_code == 404
    assert client.post(f"/api/admin/blog/{art.id}/reject", headers=admin).json()["status"] == "REJEITADO"
    assert len(client.get("/api/admin/blog", headers=admin).json()["articles"]) == 2


def test_nao_publica_sem_capa(db, monkeypatch):
    run(db)
    art = db.query(BlogArticle).first()
    art.image_id = None
    db.commit()
    monkeypatch.setattr(settings, "ADMIN_EMAILS", "boss@example.com")
    r = TestClient(app).post(f"/api/admin/blog/{art.id}/publish", headers=auth(db, "boss@example.com"))
    assert r.status_code == 422


def test_admin_status_diz_se_mostra_o_menu(db, monkeypatch):
    monkeypatch.setattr(settings, "ADMIN_EMAILS", "Boss@Example.com")
    client = TestClient(app)
    assert client.get("/api/admin/status").status_code == 401
    assert client.get("/api/admin/status", headers=auth(db, "leitor@example.com")).json() == {"is_admin": False}
    assert client.get("/api/admin/status", headers=auth(db, "boss@example.com")).json() == {"is_admin": True}


def test_capa_e_reduzida_para_a_largura_pedida_e_nunca_ampliada():
    from app.api.blog import _resized
    buf = io.BytesIO()
    Image.new("RGB", (1200, 800), "navy").save(buf, "WEBP")
    original = buf.getvalue()
    assert Image.open(io.BytesIO(_resized(original, 480))).size == (480, 320)
    assert _resized(original, 1200) == original  # já está na largura: não recomprime
    assert _resized(b"nao e imagem", 480) == b"nao e imagem"
