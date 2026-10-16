"""Filtro, pontuação e escolha das matérias (funções puras). Nada se repete: nem o link, nem o assunto."""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable, List, Optional
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
import re
import unicodedata

from app.services.blog.feeds import NEGATIVE, POSITIVE, FeedItem, Source

WINDOW_DAYS = 14
SIMILAR_TITLE = 0.55  # Jaccard de palavras a partir do qual duas matérias são «o mesmo assunto»


@dataclass
class Candidate:
    source: Source
    item: FeedItem
    score: float


def norm(text: str) -> str:
    base = unicodedata.normalize("NFD", text)
    return "".join(c for c in base if unicodedata.category(c) != "Mn").lower()


def canonical_link(url: str) -> str:
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query) if not k.lower().startswith("utm_")]
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path.rstrip("/"), urlencode(query), ""))


def _words(title: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]{4,}", norm(title))}


def title_similarity(a: str, b: str) -> float:
    wa, wb = _words(a), _words(b)
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def _count(text: str, terms: Iterable[str]) -> int:
    return sum(1 for t in terms if t in text)


def score_item(item: FeedItem, source: Source) -> float:
    title = norm(item.title)
    body = norm(f"{item.excerpt} {' '.join(item.categories)}")
    if _count(f"{title} {body}", NEGATIVE):
        return 0.0
    points = _count(title, POSITIVE) * 2 + _count(body, POSITIVE)
    if source.needs_filter:
        if points < 2:
            return 0.0
    elif points < 1:
        points = 1  # feed temático: tudo vale, mas o que casa com as palavras-chave sobe
    return points * source.weight


def is_recent(item: FeedItem, now: datetime, window_days: int = WINDOW_DAYS) -> bool:
    return bool(item.published and now - timedelta(days=window_days) <= item.published <= now + timedelta(hours=2))


def rank(per_source: List[tuple], used_links: Iterable[str], used_titles: Iterable[str],
         now: Optional[datetime] = None) -> List[Candidate]:
    """per_source: lista de (Source, [FeedItem]). Descarta repetidos por link e por título parecido."""
    now = now or datetime.now(timezone.utc)
    links = {canonical_link(u) for u in used_links}
    titles = list(used_titles)
    seen_links: set = set()
    out: List[Candidate] = []
    for source, items in per_source:
        for item in items:
            link = canonical_link(item.link)
            if link in links or link in seen_links or not is_recent(item, now):
                continue
            if any(title_similarity(item.title, t) >= SIMILAR_TITLE for t in titles):
                continue
            score = score_item(item, source)
            if score <= 0:
                continue
            seen_links.add(link)
            out.append(Candidate(source, FeedItem(item.title, link, item.excerpt, item.published, item.categories), score))
    return sorted(out, key=lambda c: c.score, reverse=True)


def choose(candidates: List[Candidate], quantity: int = 2) -> List[Candidate]:
    """Variedade: no máximo uma matéria por fonte, evitando dois assuntos parecidos na mesma rodada e
    preferindo misturar nacional e internacional."""
    chosen: List[Candidate] = []
    for c in candidates:
        if len(chosen) >= quantity:
            break
        if any(e.source.id == c.source.id for e in chosen):
            continue
        if any(title_similarity(e.item.title, c.item.title) >= SIMILAR_TITLE for e in chosen):
            continue
        chosen.append(c)
    # Se saíram só matérias do mesmo país e há outro país disponível, troca a última.
    if len(chosen) == quantity and len({c.source.country for c in chosen}) == 1:
        alt = next((c for c in candidates if c.source.country != chosen[0].source.country
                    and c.source.id not in {e.source.id for e in chosen[:-1]}
                    and all(title_similarity(e.item.title, c.item.title) < SIMILAR_TITLE for e in chosen[:-1])), None)
        if alt:
            chosen[-1] = alt
    return chosen
