"""Verificador de fidelidade usando o Jev (TypeSafe System One).

Opcional: sem TYPESAFE_API_KEY, ou se a chamada falhar, nada é verificado (falha aberta) e a
validação por marcadores de fonte continua valendo sozinha.
"""
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import List, Optional

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

URL = "https://api.typesafe.ai/v1/systemone"
MIN_CONFIDENCE = 0.6

QUESTION = {
    "type": "choice",
    "instructions": (
        "O PARAGRAFO é uma interpretação numerológica escrita a partir das FONTES. "
        "Ele se limita ao que as fontes dizem (e aos números do mapa) ou acrescenta significados, "
        "previsões, conselhos de saúde/dinheiro ou fatos que as fontes não trazem?"
    ),
    "criteria": {
        "fiel": "Todo significado afirmado está nas fontes ou é só uma reformulação delas.",
        "inventa": "Acrescenta significado, previsão, conselho ou fato que as fontes não sustentam.",
    },
}


def enabled() -> bool:
    return bool(settings.TYPESAFE_API_KEY)


def is_faithful(paragraph: str, sources: List[str]) -> bool:
    """False só quando o Jev, com confiança suficiente, aponta que o parágrafo inventa."""
    if not enabled():
        return True
    body = {
        "state": {"paragrafo": paragraph[:1500], "fontes": [s[:1200] for s in sources]},
        "model": "jev-latest",
        "questions": {"fidelidade": QUESTION},
    }
    try:
        resp = httpx.post(URL, json=body, timeout=8.0,
                          headers={"Authorization": f"Bearer {settings.TYPESAFE_API_KEY}"})
        resp.raise_for_status()
        answer = resp.json()["answers"]["fidelidade"]
        return not (answer["choice"] == "inventa" and float(answer.get("confidence", 0)) >= MIN_CONFIDENCE)
    except Exception as e:  # falha aberta: a validação por fontes segue valendo
        logger.warning("Jev indisponível, parágrafo mantido: %s", e)
        return True


def check_many(items: List[tuple]) -> List[bool]:
    """items: [(parágrafo, [textos das fontes])]; verifica em paralelo e mantém a ordem."""
    if not enabled() or not items:
        return [True] * len(items)
    with ThreadPoolExecutor(max_workers=6) as pool:
        return list(pool.map(lambda it: is_faithful(*it), items))
