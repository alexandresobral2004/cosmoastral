"""
Explicações em linguagem simples para cada momento dos Melhores Momentos.

Para cada combinação real do dia (planeta + aspecto + casa, e Lua fora de curso)
a explicação é consultada na base do RAG (get_interpretation com Groq). O
resultado fica em cache de memória, então a mesma combinação não é consultada
de novo. Se o RAG não responder, usa-se uma explicação fixa de apoio.
"""
import asyncio
import logging
import re
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# Textos sem geração pelo LLM (trechos brutos ou erro) não servem para leigos.
_NAO_GERADO = {"rag_only", "local_kb", "fallback", "none", "error", "unknown"}

_CACHE: Dict[str, str] = {}
_PADRAO_ATENCAO = re.compile(r"⚠️\s*(.+?) em (.+?) com Casa (\d+)")
_MAX_CONCURRENT = 8
_TIMEOUT_SEGUNDOS = 20.0

_FALLBACK_ASPECTO = {
    "oposição": (
        "Aspecto tenso: as energias desses dois pontos entram em atrito. Não impede a ação, "
        "mas pede mais cuidado, paciência e revisão antes de decidir."
    ),
    "quadratura": (
        "Aspecto tenso: as energias desses dois pontos entram em atrito. Não impede a ação, "
        "mas pede mais cuidado, paciência e revisão antes de decidir."
    ),
}
_FALLBACK_PLANETA = {
    "saturno": (
        "Saturno representa limites, responsabilidade e prazos. Quando forma aspecto tenso, "
        "pode trazer cobranças ou obstáculos na área da vida indicada pela casa."
    ),
    "marte": (
        "Marte representa impulso, conflito e ação. Em aspecto tenso, pede cuidado com pressa, "
        "discussões e decisões tomadas no calor do momento."
    ),
    "plutão": (
        "Plutão representa transformações profundas e disputas de poder. Em aspecto tenso, "
        "pode trazer pressões ou situações difíceis de controlar na área indicada."
    ),
}
_FALLBACK_LUA = (
    "A Lua está sem aspectos até mudar de signo. Decisões tomadas nesse período costumam "
    "ser revistas depois, então vale confirmar antes de agir."
)


def _itens_do_momento(moment: Dict) -> List[Tuple[str, str, Dict]]:
    """Retorna (chave_de_cache, rótulo, dados_para_consulta) de cada combinação do momento."""
    itens: List[Tuple[str, str, Dict]] = []
    for aspect in moment.get("aspects") or []:
        if not isinstance(aspect, dict):
            continue
        planeta = (aspect.get("planet") or "").strip()
        tipo = (aspect.get("aspect_type") or "").strip()
        casa = aspect.get("house")
        if not planeta or not tipo or casa is None:
            continue
        chave = f"{tipo.lower()}|{planeta.lower()}|{casa}"
        rotulo = f"{planeta} em {tipo.lower()} com a Casa {casa}"
        consulta = (
            f"Significado astrológico de {planeta} em {tipo.lower()} com a casa {casa}, "
            "explicado de forma simples para uma pessoa leiga que não conhece astrologia, "
            "em duas frases curtas, pensando em uma ação ou decisão do dia."
        )
        itens.append((chave, rotulo, {"tipo": tipo.lower(), "planeta": planeta.lower(), "consulta": consulta}))
    # Atenções (aspectos tensos) só chegam como texto em "reasons": "⚠️ Saturno em oposição com Casa 10"
    for texto in moment.get("reasons") or []:
        m = _PADRAO_ATENCAO.search(texto or "")
        if not m:
            continue
        planeta, tipo, casa = m.group(1).strip(), m.group(2).strip().lower(), m.group(3)
        chave = f"{tipo}|{planeta.lower()}|{casa}"
        rotulo = f"{planeta} em {tipo} com a Casa {casa}"
        consulta = (
            f"Significado astrológico de {planeta} em {tipo} com a casa {casa}, "
            "explicado de forma simples para uma pessoa leiga que não conhece astrologia, "
            "em duas frases curtas, pensando em uma ação ou decisão do dia."
        )
        itens.append((chave, rotulo, {"tipo": tipo, "planeta": planeta.lower(), "consulta": consulta}))
    if moment.get("is_moon_void"):
        itens.append((
            "lua_fora_de_curso",
            "Lua fora de curso",
            {
                "tipo": None,
                "planeta": "lua",
                "consulta": (
                    "O que significa a Lua fora de curso na astrologia, explicado de forma simples "
                    "para uma pessoa leiga, em duas frases curtas, pensando em decisões do dia."
                ),
            },
        ))
    vistos = set()
    unicos = []
    for item in itens:
        if item[0] not in vistos:
            vistos.add(item[0])
            unicos.append(item)
    return unicos


def _fallback(chave: str, dados: Dict) -> Optional[str]:
    if chave == "lua_fora_de_curso":
        return _FALLBACK_LUA
    if dados.get("tipo") in _FALLBACK_ASPECTO:
        return _FALLBACK_ASPECTO[dados["tipo"]]
    if dados.get("planeta") in _FALLBACK_PLANETA:
        return _FALLBACK_PLANETA[dados["planeta"]]
    return None


def _consultar_rag(consulta: str) -> Optional[str]:
    """Consulta síncrona na base do RAG. Só aceita texto gerado pelo LLM."""
    from app.services.rag_service_fastembed import get_rag_service

    rag = get_rag_service()
    if rag is None:
        return None
    resp = rag.get_interpretation(
        custom_query=consulta,
        use_groq=True,
        top_k=5,
        category="astrology",
    )
    if not resp or resp.get("generated_by") in _NAO_GERADO:
        return None
    texto = resp.get("interpretation")
    if not isinstance(texto, str) or len(texto.strip()) < 30:
        return None
    return _resumir(texto.strip())


_PROMPT_RESUMO = (
    "Resuma o texto em no máximo duas frases curtas, em português simples, para uma pessoa "
    "leiga que não conhece astrologia. Diga o que significa e o que isso pode pedir na vida "
    "prática. Não use títulos, asteriscos, listas nem seções de passado, presente ou futuro."
)


def _resumir(texto: str) -> Optional[str]:
    """Resume o texto da base em duas frases simples, usando o provedor de IA."""
    from app.services.ai_provider_service import get_ai_provider

    provider = get_ai_provider()
    if provider is None:
        return None
    try:
        resumo = provider.generate_text(
            system_prompt=_PROMPT_RESUMO,
            user_prompt=texto,
            temperature=0.3,
            max_tokens=160,
        )
    except Exception as e:
        logger.warning("Melhores momentos: falha ao resumir texto do RAG: %s", e)
        return None
    if not isinstance(resumo, str):
        return None
    limpo = resumo.replace("**", "").replace("#", "").strip()
    return limpo or None


async def _explicar(chave: str, dados: Dict) -> Optional[str]:
    try:
        texto = await asyncio.wait_for(
            asyncio.to_thread(_consultar_rag, dados["consulta"]),
            timeout=_TIMEOUT_SEGUNDOS,
        )
    except Exception as e:  # timeout, índice indisponível ou erro do provedor
        logger.warning("Melhores momentos: RAG não respondeu para %s: %s", chave, e)
        return None
    return texto


async def attach_explanations(moments: List[Dict]) -> None:
    """Acrescenta em cada momento a lista `explanations` [{term, text}], consultando o RAG."""
    itens_por_momento = [_itens_do_momento(m) for m in moments]

    pendentes: Dict[str, Dict] = {}
    for itens in itens_por_momento:
        for chave, _rotulo, dados in itens:
            if chave not in _CACHE and chave not in pendentes:
                pendentes[chave] = dados

    if pendentes:
        semaforo = asyncio.Semaphore(_MAX_CONCURRENT)

        async def _buscar(chave: str, dados: Dict):
            async with semaforo:
                texto = await _explicar(chave, dados)
                if texto:
                    _CACHE[chave] = texto

        await asyncio.gather(*(_buscar(c, d) for c, d in pendentes.items()))

    # Cada explicação aparece só na primeira vez em que o termo surge (ordem cronológica)
    # Atenções (aspectos tensos, planetas difíceis, Lua fora de curso) sempre têm explicação em cada card
    ja_mostrados = set()
    for moment, itens in zip(moments, itens_por_momento):
        explicacoes = []
        for chave, rotulo, dados in itens:
            e_atencao = (
                chave == "lua_fora_de_curso"
                or dados.get("tipo") in _FALLBACK_ASPECTO
                or dados.get("planeta") in _FALLBACK_PLANETA
            )
            if chave in ja_mostrados and not e_atencao:
                continue
            texto = _CACHE.get(chave) or _fallback(chave, dados)
            if texto:
                explicacoes.append({"term": rotulo, "text": texto})
                ja_mostrados.add(chave)
        moment["explanations"] = explicacoes
