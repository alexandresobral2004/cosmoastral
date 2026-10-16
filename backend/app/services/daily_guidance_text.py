"""
Texto da orientação diária: modelo em código (sempre disponível) e versão escrita pela IA.

A IA recebe apenas o JSON do dia e é barrada se citar astros ou números fora dele, ou se
usar linguagem fatalista. Qualquer falha cai no texto-modelo, que nunca fica vazio.
"""
import json
import re
from typing import Any, Dict, List, Optional

from app.services.daily_scoring import THEME_NAMES, THEMES

TEMPLATE_VERSION = 1

SYSTEM_PROMPT = """Você é um conselheiro de autocuidado e planejamento do dia, com tom acolhedor e direto, como um alerta gentil de aplicativo de bem-estar.
Receberá um JSON com o dia do usuário e deve escrever somente a partir dele.
Regras:
1. Zero fatalismo: nunca diga que o dia será ruim, nem preveja acidentes, doenças ou perdas. Fale de tendências e escolhas.
2. Tensão vira «energia sobrando», «pouca paciência» ou «pede cuidado», com uma saída prática.
3. Cite apenas astros, signos e números que aparecem no JSON. Não invente trânsitos.
4. Sem jargão pesado. Português do Brasil, frases curtas.
5. Não dê conselho médico, jurídico ou de investimento.
Responda SOMENTE com JSON: {"clima": "até 3 frases", "acoes": [{"tipo": "fazer" ou "evitar", "texto": "uma frase"}]} com 2 a 4 ações."""

FATALIST = re.compile(r"\b(dia ruim|desgra[cç]a|acidente|doen[cç]a|vai perder|v[aã]o perder|"
                      r"fracasso|tragédia|morte|catástrofe|azar)\b", re.IGNORECASE)
KNOWN_ASTROS = ["Sol", "Lua", "Mercúrio", "Vênus", "Marte", "Júpiter", "Saturno", "Urano",
                "Netuno", "Plutão"]

FAVOR = {
    "amor": "Cuide de quem você ama: um gesto simples de atenção vale mais que um grande plano.",
    "trabalho": "Avance nas tarefas que pedem foco e entregue o que estava pendente.",
    "dinheiro": "Bom momento para organizar contas, orçamento e prioridades de gasto.",
    "emocao": "Reserve um tempo para sentir e respirar; escrever como você está ajuda.",
    "comunicacao": "Converse, escreva e alinhe pendências por mensagem ou ligação.",
    "energia": "Use a disposição do dia para começar o que vem adiando e se movimentar.",
}
EVITAR = {
    "amor": "Evite discussões sobre a relação no calor do momento; deixe para quando estiver mais calmo.",
    "trabalho": "Evite assumir compromissos novos ou decisões de longo prazo agora.",
    "dinheiro": "Adie compras grandes e decisões financeiras por impulso.",
    "emocao": "Evite reagir no automático; dê um tempo antes de responder o que mexeu com você.",
    "comunicacao": "Releia antes de enviar mensagens importantes e adie conversas delicadas.",
    "energia": "Evite se sobrecarregar; escolha uma prioridade e pare por aí.",
}


def _top(themes: Dict[str, float], reverse: bool) -> List[str]:
    return sorted(THEMES, key=lambda t: themes[t], reverse=reverse)


def fallback_text(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Texto-modelo montado só com os dados calculados."""
    themes = payload["themes"]
    best, worst = _top(themes, True), _top(themes, False)
    day = payload["personal"]["day"]
    parts = []
    if themes[best[0]] >= 0.2:
        parts.append(f"O dia favorece {THEME_NAMES[best[0]]}"
                     + (f" e {THEME_NAMES[best[1]]}" if themes[best[1]] >= 0.2 else "") + ".")
    else:
        parts.append("Dia de ritmo moderado: sem grandes empurrões, vale manter a rotina.")
    if themes[worst[0]] <= -0.2:
        parts.append(f"Vá com mais cuidado em {THEME_NAMES[worst[0]]}.")
    parts.append(f"Seu dia pessoal é {day}.")
    if payload.get("convergences"):
        parts.append("Céu e números apontam na mesma direção, o que reforça o tom do dia.")
    acoes = [{"tipo": "fazer", "texto": FAVOR[t]} for t in best[:2] if themes[t] >= 0.2]
    if themes[worst[0]] <= -0.2:
        acoes.append({"tipo": "evitar", "texto": EVITAR[worst[0]]})
    voc = (payload.get("sky", {}).get("void_of_course") or {})
    if voc.get("active"):
        fim = f" até {voc['ends_at']}" if voc.get("ends_at") else ""
        acoes.append({"tipo": "evitar", "texto": f"A Lua está fora de curso{fim}: "
                      "evite assinar, comprar ou iniciar algo importante nesse período."})
    if not acoes:
        acoes.append({"tipo": "fazer", "texto": "Mantenha a rotina e observe como você se sente."})
    return {"clima": " ".join(parts), "acoes": acoes, "gerado_por": "modelo"}


def build_user_prompt(payload: Dict[str, Any]) -> str:
    compact = {k: payload[k] for k in ("personal", "sky", "transits", "labels", "convergences", "tensions")
               if k in payload}
    return "Dados do dia:\n" + json.dumps(compact, ensure_ascii=False, sort_keys=True)


def _allowed_terms(payload: Dict[str, Any]) -> set:
    raw = json.dumps(payload, ensure_ascii=False)
    return {a for a in KNOWN_ASTROS if a in raw}


def validate_ai_text(data: Any, payload: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Devolve o texto limpo ou None se for reprovado."""
    if not isinstance(data, dict) or not isinstance(data.get("clima"), str):
        return None
    acoes = data.get("acoes")
    if not isinstance(acoes, list) or not 1 <= len(acoes) <= 5:
        return None
    clean = []
    for a in acoes:
        if not isinstance(a, dict) or a.get("tipo") not in ("fazer", "evitar") \
                or not isinstance(a.get("texto"), str) or not a["texto"].strip():
            return None
        clean.append({"tipo": a["tipo"], "texto": a["texto"].strip()})
    whole = data["clima"] + " " + " ".join(a["texto"] for a in clean)
    if FATALIST.search(whole) or len(data["clima"]) > 600:
        return None
    allowed = _allowed_terms(payload)
    for astro in KNOWN_ASTROS:
        if astro not in allowed and re.search(rf"\b{astro}\b", whole):
            return None
    return {"clima": data["clima"].strip(), "acoes": clean}


def ai_text(payload: Dict[str, Any], generate, attempts: int = 2,
            verify=None) -> Optional[Dict[str, Any]]:
    """`generate` é provider.generate_text; `verify(texto, dados)` (o Jev) é opcional e devolve
    False para reprovar. None = usar o texto-modelo."""
    prompt = build_user_prompt(payload)
    for _ in range(attempts):
        try:
            raw = generate(system_prompt=SYSTEM_PROMPT, user_prompt=prompt, temperature=0.4, max_tokens=500)
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            clean = validate_ai_text(json.loads(match.group(0)), payload) if match else None
        except Exception:
            clean = None
        if clean:
            verdict = verify(clean["clima"] + "\n" + "\n".join(a["texto"] for a in clean["acoes"]),
                             build_user_prompt(payload)) if verify else None
            if verdict is False:
                continue
            clean["gerado_por"] = "ia"
            clean["verificado_por_jev"] = verdict is True
            return clean
    return None
