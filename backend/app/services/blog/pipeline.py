"""Rodada do robô de artigos: céu da semana + um tema perene + curadorias de matérias de referência.

Rodada manual vira RASCUNHO (quem publica é um administrador). Rodada agendada publica sozinha
se o Jev conferiu todos os parágrafos; o que ele não conferir fica como RASCUNHO.
"""
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional
import random
import re

import httpx
from lxml import html as lxml_html
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.database import BlogArticle, BlogRun
from app.services.blog import feeds, images, selection, topics, writer

MIN_DAYS_BETWEEN_RUNS = 5
ARTICLE_TEXT_LIMIT = 7000


def fetch_article_text(url: str, client: Optional[httpx.Client] = None) -> str:
    """Texto corrido da matéria, só como material de leitura para a IA (nunca vai ao ar)."""
    own = client is None
    client = client or httpx.Client(timeout=feeds.FEED_TIMEOUT_SECONDS, follow_redirects=True,
                                    headers={"User-Agent": feeds.USER_AGENT})
    try:
        response = client.get(url)
        response.raise_for_status()
        tree = lxml_html.fromstring(response.content)
        for bad in tree.xpath("//script|//style|//nav|//footer|//aside|//form"):
            bad.getparent().remove(bad)
        scope = (tree.xpath("//article") or [tree])[0]
        paragraphs = [re.sub(r"\s+", " ", p.text_content()).strip() for p in scope.xpath(".//p")]
        text = "\n".join(p for p in paragraphs if len(p) > 60)
        return text[:ARTICLE_TEXT_LIMIT]
    except Exception as e:
        print(f"[BLOG] Texto da matéria indisponível ({type(e).__name__}): {url}")
        return ""
    finally:
        if own:
            client.close()


def _unique_slug(db: Session, title: str) -> str:
    base = writer.slugify(title)
    slug, n = base, 2
    while db.query(BlogArticle).filter_by(slug=slug).first():
        slug, n = f"{base[:74]}-{n}", n + 1
    return slug


def _jev_notes(article: Dict[str, Any], material: str) -> Dict[str, Any]:
    """O Jev confere cada parágrafo contra o material. Falha aberta: sem Jev, só registra que não conferiu."""
    from app.services import jev_service

    paragraphs = [p for s in article["secoes"] for p in s.get("paragrafos", [])]
    if not jev_service.enabled():
        return {"jev": "não conferido", "inventa": 0}
    # o Jev lê até 1200 caracteres por fonte: o material vai em pedaços para ele ver a matéria inteira
    chunks = [material[i:i + 1200] for i in range(0, min(len(material), 9600), 1200)]
    verdicts = jev_service.check_many([(p, chunks, "") for p in paragraphs])
    flagged = [p[:160] for p, v in zip(paragraphs, verdicts) if v is False]
    # "conferido" só quando o Jev disse que é fiel em todo parágrafo; None (timeout, erro) não é aprovação
    tudo_conferido = bool(paragraphs) and all(v is True for v in verdicts)
    return {"jev": "conferido" if tudo_conferido else "incompleto", "inventa": len(flagged),
            "paragrafos_suspeitos": flagged}


def deve_publicar(*, auto: bool, notes: Dict[str, Any], image_id: Optional[int]) -> bool:
    """Rodada agendada publica sozinha só com o Jev conferindo tudo e com capa; o resto fica rascunho."""
    return auto and notes["jev"] == "conferido" and notes["inventa"] == 0 and image_id is not None


def _save(db: Session, kind: str, key: str, article: Dict[str, Any], material: str, origin: Optional[Dict[str, Any]],
          sources: List[Dict[str, str]], cover=images.generate_image_bytes, auto: bool = False) -> BlogArticle:
    image_id = images.create_cover(db, article["cena_imagem"], cover)
    notes = _jev_notes(article, material)
    publish = deve_publicar(auto=auto, notes=notes, image_id=image_id)
    row = BlogArticle(
        slug=_unique_slug(db, article["titulo"]), kind=kind, status="PUBLICADO" if publish else "RASCUNHO",
        published_at=datetime.now(timezone.utc) if publish else None,
        title=article["titulo"].strip(), description=article["descricao"].strip(),
        category=writer.category_for(kind, article.get("area", "geral")), summary=article["resumo"].strip(),
        sections=[{"titulo": s["titulo"].strip(), "paragrafos": s["paragrafos"], "lista": s.get("lista", [])}
                  for s in article["secoes"]],
        sources=sources, origin=origin, topic_key=key, image_id=image_id,
        image_alt=article["alt_imagem"].strip(), review_notes=notes,
    )
    db.add(row)
    db.commit()
    return row


def _discard(discarded: List[Dict[str, str]], title: str, reason: str) -> None:
    print(f"[BLOG] Descartado '{title[:60]}': {reason}")
    discarded.append({"titulo": title[:120], "motivo": reason[:300]})


def recently_ran(db: Session, now: datetime) -> bool:
    cutoff = now - timedelta(days=MIN_DAYS_BETWEEN_RUNS)
    return db.query(BlogRun).filter(BlogRun.trigger == "agendada", BlogRun.created > 0,
                                    BlogRun.started_at >= cutoff).first() is not None


def run_round(db: Session, generate: Callable[..., str], trigger: str = "manual", now: Optional[datetime] = None,
              curation_count: Optional[int] = None, fetch_source=feeds.fetch_source, fetch_text=fetch_article_text,
              cover=images.generate_image_bytes) -> Dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    if trigger == "agendada" and recently_ran(db, now):
        return {"skipped": "já houve uma rodada nos últimos %d dias" % MIN_DAYS_BETWEEN_RUNS}
    auto = trigger == "agendada"
    run = BlogRun(trigger=trigger, created=0, discarded=[])
    db.add(run)
    db.commit()
    created: List[str] = []
    discarded: List[Dict[str, str]] = []

    existing = db.query(BlogArticle).all()
    used_keys = {a.topic_key for a in existing if a.topic_key}
    used_titles = [a.title for a in existing] + [(a.origin or {}).get("titulo", "") for a in existing]
    used_links = [(a.origin or {}).get("url", "") for a in existing if a.origin]
    style = lambda: random.choice(writer.STYLES)

    # 1) Céu da semana (dados calculados pela Swiss Ephemeris)
    wkey = topics.week_key(now)
    if wkey not in used_keys:
        try:
            material = topics.sky_week_material(now)
            res = writer.write_article("CEU_SEMANA", material, generate, style())
            if res["ok"]:
                _save(db, "CEU_SEMANA", wkey, res["article"], material, None,
                      [{"titulo": "Efemérides calculadas pelo CosmoAstral (Swiss Ephemeris)",
                        "url": "https://www.cosmoastral.com.br/ceu-de-hoje"}], cover, auto)
                created.append(res["article"]["titulo"])
            else:
                _discard(discarded, f"Céu da semana {wkey}", res["reason"])
        except Exception as e:
            _discard(discarded, f"Céu da semana {wkey}", f"erro: {type(e).__name__}: {e}")

    # 2) Um tema perene por rodada
    topic = topics.next_topic(used_keys)
    if topic:
        try:
            res = writer.write_article("TEMA", f"Tema: {topic['title']}\nÁrea em foco: {topic.get('area', 'geral')}\n{topic['brief']}", generate, style())
            if res["ok"]:
                _save(db, "TEMA", f"tema-{topic['key']}", res["article"], topic["brief"], None, [], cover, auto)
                created.append(res["article"]["titulo"])
            else:
                _discard(discarded, topic["title"], res["reason"])
        except Exception as e:
            _discard(discarded, topic["title"], f"erro: {type(e).__name__}: {e}")

    # 3) Curadoria: matérias de referência, interpretadas
    quantity = settings.BLOG_ARTICLES_PER_WEEK if curation_count is None else curation_count
    if quantity > 0:
        per_source = [(s, fetch_source(s)) for s in feeds.SOURCES]
        ranked = selection.rank(per_source, used_links, used_titles, now)
        made = 0
        for cand in selection.choose(ranked, quantity + 2):
            if made >= quantity:
                break
            try:
                page = fetch_text(cand.item.link)
                body = page or cand.item.excerpt
                material = (f"Veículo: {cand.source.name} ({cand.source.country}, idioma original: {cand.source.language})\n"
                            f"Título original: {cand.item.title}\nTexto da matéria:\n{body}")
                res = writer.write_article("CURADORIA", material, generate, style(), source_text=f"{cand.item.title} {body}")
                if not res["ok"]:
                    _discard(discarded, cand.item.title, res["reason"])
                    continue
                key = "curadoria-" + selection.canonical_link(cand.item.link)[-100:]
                a = res["article"]
                _save(db, "CURADORIA", key, a, material,
                      {"veiculo": cand.source.name, "pais": cand.source.country, "titulo": cand.item.title, "url": cand.item.link},
                      [{"titulo": f"{cand.source.name}: {cand.item.title}", "url": cand.item.link}], cover, auto)
                created.append(a["titulo"])
                made += 1
            except Exception as e:
                db.rollback()
                _discard(discarded, cand.item.title, f"erro: {type(e).__name__}: {e}")

    run.finished_at = datetime.now(timezone.utc)
    run.created = len(created)
    run.discarded = discarded
    db.commit()
    return {"created": created, "discarded": discarded}

