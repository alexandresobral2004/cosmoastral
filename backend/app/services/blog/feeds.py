"""Fontes de referência (nacionais e internacionais) e leitura de feeds RSS/Atom.

Só o título e o trecho público do feed chegam ao redator. O artigo nunca copia a matéria: ele a interpreta
e leva o leitor ao original.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape
from typing import List, Optional
import re

import httpx
from lxml import etree

FEED_TIMEOUT_SECONDS = 15
USER_AGENT = "Mozilla/5.0 (compatible; CosmoAstralBot/1.0; +https://www.cosmoastral.com.br)"


@dataclass(frozen=True)
class Source:
    id: str
    name: str
    country: str  # BR | US | UK
    language: str  # pt | en
    feed: str
    weight: float = 1.0
    needs_filter: bool = True  # feed geral: só entra o que casa com as palavras-chave


# Feeds testados em 16/10/2026. Para trocar uma fonte, edite esta lista.
SOURCES: List[Source] = [
    Source("earthsky", "EarthSky", "US", "en", "https://earthsky.org/feed/", 1.2, needs_filter=False),
    Source("nasa", "NASA", "US", "en", "https://www.nasa.gov/feed/", 1.0),
    Source("space", "Space.com", "US", "en", "https://www.space.com/feeds/all", 1.0),
    Source("livescience", "Live Science", "US", "en", "https://www.livescience.com/feeds/all", 0.7),
    Source("cafeastrology", "Cafe Astrology", "US", "en", "https://cafeastrology.com/feed", 1.0, needs_filter=False),
    Source("bbc-brasil", "BBC News Brasil", "UK", "pt", "https://feeds.bbci.co.uk/portuguese/rss.xml", 0.8),
    Source("cnn-brasil", "CNN Brasil", "BR", "pt", "https://www.cnnbrasil.com.br/feed/", 0.8),
]

# O que interessa a quem acompanha astrologia, astronomia do céu visível e numerologia.
POSITIVE = [
    "astrologia", "astrologo", "astrologa", "signo", "mapa astral", "horoscopo", "numerologia", "tarot",
    "lua cheia", "lua nova", "eclipse", "retrogrado", "retrograda", "equinocio", "solsticio", "conjuncao",
    "mercurio", "venus", "marte", "jupiter", "saturno", "netuno", "plutao", "urano", "planeta", "chuva de meteoros",
    "astrology", "zodiac", "horoscope", "numerology", "full moon", "new moon", "retrograde", "equinox", "solstice",
    "conjunction", "meteor shower", "supermoon", "planetary", "birth chart", "sky this", "night sky",
]
NEGATIVE = [
    "guerra", "eleicao", "eleicoes", "morte", "morre", "assassin", "crime", "policia", "bolsa de valores",
    "war", "election", "killed", "murder", "stock market", "cryptocurrency", "lawsuit",
    "previsoes de morte", "voce vai morrer",
]


@dataclass
class FeedItem:
    title: str
    link: str
    excerpt: str
    published: Optional[datetime]
    categories: List[str] = field(default_factory=list)


def _text(node, path: str, ns=None) -> str:
    found = node.find(path, ns) if ns else node.find(path)
    return (found.text or "").strip() if found is not None and found.text else ""


def _strip_html(raw: str) -> str:
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", raw))).strip()


def _parse_date(raw: str) -> Optional[datetime]:
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        try:
            dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def parse_feed(xml_bytes: bytes) -> List[FeedItem]:
    """Lê RSS 2.0 e Atom. Sem entidades externas e sem rede (parser seguro)."""
    parser = etree.XMLParser(resolve_entities=False, no_network=True, recover=True, huge_tree=False)
    root = etree.fromstring(xml_bytes, parser)
    if root is None:
        return []
    items: List[FeedItem] = []
    content_ns = {"c": "http://purl.org/rss/1.0/modules/content/", "a": "http://www.w3.org/2005/Atom"}
    for node in root.iter("item"):
        excerpt = _text(node, "description") or _text(node, "c:encoded", content_ns)
        items.append(FeedItem(
            title=_strip_html(_text(node, "title")),
            link=_text(node, "link"),
            excerpt=_strip_html(excerpt)[:1200],
            published=_parse_date(_text(node, "pubDate")),
            categories=[_strip_html(c.text or "") for c in node.findall("category")],
        ))
    for node in root.iter("{http://www.w3.org/2005/Atom}entry"):
        link_node = node.find("a:link", content_ns)
        excerpt = _text(node, "a:summary", content_ns) or _text(node, "a:content", content_ns)
        items.append(FeedItem(
            title=_strip_html(_text(node, "a:title", content_ns)),
            link=(link_node.get("href") if link_node is not None else "") or "",
            excerpt=_strip_html(excerpt)[:1200],
            published=_parse_date(_text(node, "a:updated", content_ns) or _text(node, "a:published", content_ns)),
        ))
    return [i for i in items if i.title and i.link.startswith("http")]


def fetch_source(source: Source, client: Optional[httpx.Client] = None) -> List[FeedItem]:
    """Baixa um feed. Falha de uma fonte não derruba as outras: devolve lista vazia."""
    own = client is None
    client = client or httpx.Client(timeout=FEED_TIMEOUT_SECONDS, follow_redirects=True, headers={"User-Agent": USER_AGENT})
    try:
        response = client.get(source.feed)
        response.raise_for_status()
        return parse_feed(response.content)
    except (httpx.HTTPError, etree.XMLSyntaxError) as e:
        print(f"[BLOG] Feed {source.id} indisponível: {type(e).__name__}: {e}")
        return []
    finally:
        if own:
            client.close()
