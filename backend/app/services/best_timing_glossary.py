"""
Explicações em linguagem simples para os termos dos Melhores Momentos.

Cada termo (tipo de aspecto, planeta, casa, Lua fora de curso) é explicado uma
vez pela base do RAG e guardado em memória. Falhas do RAG não quebram a agenda:
o momento simplesmente sai sem explicação.
"""
import asyncio
import logging
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

_CACHE: Dict[str, str] = {}
_MAX_CONCURRENT = 4

# Explicações fixas para os termos que geram "Atenções". Usadas quando o RAG
# não responde (ex.: RAG não configurado em produção).
_FALLBACK: Dict[str, str] = {
    "aspecto:oposição": (
        "Aspecto tenso: as energias desses dois pontos entram em atrito. Não impede a ação, "
        "mas pede mais cuidado, paciência e revisão antes de decidir."
    ),
    "aspecto:quadratura": (
        "Aspecto tenso: as energias desses dois pontos entram em atrito. Não impede a ação, "
        "mas pede mais cuidado, paciência e revisão antes de decidir."
    ),
    "planeta:saturno": (
        "Saturno representa limites, responsabilidade e prazos. Quando forma aspecto tenso, "
        "pode trazer cobranças ou obstáculos na área da vida indicada pela casa."
    ),
    "planeta:marte": (
        "Marte representa impulso, conflito e ação. Em aspecto tenso, pede cuidado com pressa, "
        "discussões e decisões tomadas no calor do momento."
    ),
    "planeta:plutão": (
        "Plutão representa transformações profundas e disputas de poder. Em aspecto tenso, "
        "pode trazer pressões ou situações difíceis de controlar na área indicada."
    ),
    "lua_fora_de_curso": (
        "A Lua está sem aspectos até mudar de signo. Decisões tomadas nesse período costumam "
        "ser revistas depois, então vale confirmar antes de agir."
    ),
}

_QUERY = (
    "Explique em linguagem simples, para uma pessoa leiga que não conhece astrologia, "
    "o que significa {label} na astrologia. Responda em no máximo duas frases curtas."
)


def _terms_of(moment: Dict) -> List[Tuple[str, str]]:
    """Retorna (chave_de_cache, rótulo) dos termos presentes no momento."""
    terms: List[Tuple[str, str]] = []
    for aspect in moment.get("aspects") or []:
        if not isinstance(aspect, dict):
            continue
        aspect_type = (aspect.get("aspect_type") or "").strip()
        planet = (aspect.get("planet") or "").strip()
        house = aspect.get("house")
        if aspect_type:
            terms.append((f"aspecto:{aspect_type.lower()}", aspect_type.capitalize()))
        if planet:
            terms.append((f"planeta:{planet.lower()}", planet))
        if house is not None:
            terms.append((f"casa:{house}", f"Casa {house}"))
    if moment.get("is_moon_void"):
        terms.append(("lua_fora_de_curso", "Lua fora de curso"))
    # Remove repetidos mantendo a ordem
    vistos = set()
    unicos = []
    for chave, rotulo in terms:
        if chave not in vistos:
            vistos.add(chave)
            unicos.append((chave, rotulo))
    return unicos


async def _explicar(client, label: str) -> Optional[str]:
    try:
        resp = await client.get_interpretation(
            custom_query=_QUERY.format(label=label),
            use_groq=True,
            top_k=5,
        )
    except Exception as e:  # RAG indisponível ou erro de rede
        logger.warning("Glossário de melhores momentos: falha ao consultar RAG para %s: %s", label, e)
        return None
    texto = (resp or {}).get("interpretation")
    if not isinstance(texto, str) or not texto.strip():
        return None
    return texto.strip()


async def attach_explanations(moments: List[Dict]) -> None:
    """Acrescenta em cada momento a lista `explanations` [{term, text}]."""
    from app.services.rag_client import get_rag_client

    termos_por_momento = [_terms_of(m) for m in moments]
    pendentes: Dict[str, str] = {}
    for termos in termos_por_momento:
        for chave, rotulo in termos:
            if chave not in _CACHE and chave not in pendentes:
                pendentes[chave] = rotulo

    if pendentes:
        client = get_rag_client()
        if client is not None:
            semaforo = asyncio.Semaphore(_MAX_CONCURRENT)

            async def _buscar(chave: str, rotulo: str):
                async with semaforo:
                    texto = await _explicar(client, rotulo)
                    if texto:
                        _CACHE[chave] = texto

            await asyncio.gather(*(_buscar(c, r) for c, r in pendentes.items()))

    for moment, termos in zip(moments, termos_por_momento):
        explicacoes = []
        for chave, rotulo in termos:
            texto = _CACHE.get(chave) or _FALLBACK.get(chave)
            if texto:
                explicacoes.append({"term": rotulo, "text": texto})
        moment["explanations"] = explicacoes
