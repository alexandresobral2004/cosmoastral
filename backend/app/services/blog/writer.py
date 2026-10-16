"""Redator dos artigos do blog: pede o texto à IA e aplica as travas antes de salvar o rascunho.

A IA só escreve em cima do material recebido (matéria interpretada, dados calculados pelo sistema ou
o roteiro de um tema). Tudo o que ela devolver passa por: tamanho, vocabulário, números, cópia e fatalismo.
"""
from typing import Any, Callable, Dict, List, Optional
import json
import re
import unicodedata

from app.core.config import settings
from app.services.daily_guidance_text import FATALIST

KINDS = {
    "CURADORIA": {"words": (420, 900), "category": "Atualidades do céu"},
    "CEU_SEMANA": {"words": (450, 900), "category": "Céu da semana"},
    "TEMA": {"words": (500, 1000), "category": "Guias"},
}
# Área da vida em foco: vira a categoria do artigo quando ele é sobre uma delas.
AREAS = {"amor": "Amor e relacionamentos", "familia": "Família", "trabalho": "Vida profissional",
         "saude": "Saúde e bem-estar", "geral": None}

RULES = """Você escreve para o blog do CosmoAstral (astrologia e numerologia), em português do Brasil, para um leitor curioso e sem formação técnica.

Regras obrigatórias:
- Use SOMENTE as informações do material entre as tags. Não invente datas, números, nomes, estudos nem citações. Se o material não sustenta algo, não escreva.
- Quando o material for uma matéria de outro veículo: INTERPRETE. Explique o que ela quer dizer, dê o contexto e o que muda para o leitor, sempre atribuindo ("Segundo a NASA...", "De acordo com o EarthSky..."). Nunca copie nem traduza frase a frase; nunca cite entre aspas. Termine levando o leitor à matéria original.
- Astrologia e numerologia são tradições simbólicas, não ciência. Escreva «na astrologia, costuma-se associar...» e nunca como fato ou previsão. Nada de fatalismo (doença, acidente, perda, «dia ruim»), nada de promessa de resultado, nada de conselho médico, financeiro ou jurídico.
- Texto de leitura completa. O corpo (títulos, parágrafos e listas) precisa ter NO MÍNIMO {alvo} palavras e no máximo {maximo}: escreva 5 seções, cada uma com 3 parágrafos de 4 a 5 frases. Texto curto será rejeitado. «lista» (itens curtos) é opcional e no máximo uma vez.
- Linguagem: simples, como uma conversa com um amigo que entende de astrologia. Palavras do dia a dia, frases curtas (até 20 palavras), voz ativa. Sempre que usar um termo técnico (trânsito, aspecto, casa, retrógrado), explique em uma frase curta, sem jargão solto. Humana e acolhedora: reconheça o que a pessoa pode estar sentindo, sem julgar e sem sermão.
- Informativo e prático: cada artigo precisa ensinar algo e terminar com uma seção «Na prática» com 3 sugestões pequenas e concretas que a pessoa pode fazer hoje ou nesta semana (uma conversa, uma pausa, um jeito de organizar o dia). Use exemplos do cotidiano (jantar em família, reunião, primeiro encontro, noite mal dormida), sem inventar dados.
- Áreas da vida: quando o assunto permitir, relacione com amor e relacionamentos, família, vida profissional e saúde e bem-estar. Em «saúde», fale só de bem-estar e autocuidado (sono, pausas, rotina, estresse, emoções, hábitos leves). Nunca cite doenças, sintomas, exames, remédios nem tratamentos; diga que, se algo preocupar, a pessoa deve procurar um profissional de saúde.
- Voz: fale com o leitor por «você», sem frase de abertura vazia e sem fechamento que repete o que já foi dito. Varie o início das frases.
- Proibido: «no mundo atual», «nos dias de hoje», «é fundamental», «é essencial», «é crucial», «vale ressaltar», «vale destacar», «nesse sentido», «em suma», «em resumo», «não é segredo que», «cada vez mais», «jornada», «potencializar», «alavancar», «desbloquear», «mergulhar», «um verdadeiro», «fique atento».
- «area»: a área principal do artigo, uma destas: "amor", "familia", "trabalho", "saude" ou "geral".
- «titulo»: até 65 caracteres, assunto principal no começo, sem clickbait. «descricao»: entre 110 e 150 caracteres contados com espaços (uma ou duas frases). «resumo»: resposta direta em até 2 frases.
- «alt_imagem»: 40 a 120 caracteres descrevendo a capa. «cena_imagem»: descrição em INGLÊS de uma cena visual concreta e específica deste artigo (objeto, paisagem, luz), sem pessoas em primeiro plano, sem texto, letras, números, logotipos ou símbolos de marcas.

Responda APENAS com JSON válido neste formato:
{{"relevante": true, "motivo": "", "area": "geral", "titulo": "", "descricao": "", "resumo": "", "alt_imagem": "", "cena_imagem": "",
  "secoes": [{{"titulo": "", "paragrafos": [""], "lista": []}}]}}
Se o material não servir ao leitor do blog, responda com "relevante": false e explique em "motivo" (demais campos vazios)."""

STYLES = [
    "Abra com uma pergunta que o leitor se faria ao ver a notícia e responda logo em seguida.",
    "Abra por uma cena do dia a dia (olhar o céu à noite, planejar a semana) e conecte com o assunto.",
    "Abra direto pelo fato principal, em tom de conversa.",
    "Abra pela dúvida mais comum sobre o tema e organize o texto em torno de respondê-la.",
    "Tom de quem explica a um amigo curioso: próximo, sem sermão.",
]

CLICHES = re.compile(
    r"\bno mundo atual\b|\bnos dias de hoje\b|(?<!\w)[eé] (?:fundamental|essencial|crucial)\b|\bvale (?:ressaltar|destacar)\b|"
    r"\bnesse sentido\b|\bem suma\b|\bem resumo\b|\bn[aã]o [eé] segredo que\b|\bcada vez mais\b|\bjornada\b|"
    r"\bpotencializ\w+|\balavanc\w+|\bdesbloque\w+|\bmergulh\w+|\bum verdadeiro\b|\bfique atento\b", re.I)
RISK = re.compile(r"\b(diagn[oó]stico|tratamento|medicamentos?|rem[eé]dios?|cura|curar|dosagem|garante|garantid[oa]s?|"
                  r"milagre|milagros[oa]|invista|investimento garantido|processo judicial)\b", re.I)
MAX_FREE_NUMBER = 12  # números pequenos (listas, «3 dicas») não precisam constar no material


def _plain(text: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn").lower()


def full_text(a: Dict[str, Any]) -> str:
    parts = [a.get("titulo", ""), a.get("descricao", ""), a.get("resumo", "")]
    for s in a.get("secoes", []):
        parts += [s.get("titulo", ""), *s.get("paragrafos", []), *s.get("lista", [])]
    return "\n".join(parts)


def copied_spans(source: str, generated: str, n: int = 7) -> List[str]:
    """Trechos de n palavras seguidas do original que reaparecem no texto gerado."""
    words = lambda s: re.sub(r"[^\w\s]", " ", _plain(s)).split()
    src = words(source)
    gen = " " + " ".join(words(generated)) + " "
    return [" ".join(src[i:i + n]) for i in range(len(src) - n + 1) if f" {' '.join(src[i:i + n])} " in gen]


def unsupported_numbers(material: str, generated: str) -> List[str]:
    known = set(re.findall(r"\d+", material))
    bad = []
    for tok in re.findall(r"\d+", generated):
        if tok not in known and int(tok) > MAX_FREE_NUMBER and tok not in bad:
            bad.append(tok)
    return bad


def fix_description(a: Dict[str, Any]) -> None:
    """A IA conta mal caracteres. Se a descrição sair fora de 100 a 160, monta uma com frases inteiras
    da própria descrição e do resumo do artigo (nunca corta no meio de uma frase)."""
    desc = (a.get("descricao") or "").strip()
    if 100 <= len(desc) <= 160:
        return
    sentences = [x.strip() for x in re.split(r"(?<=[.!?])\s+", f"{desc} {a.get('resumo', '')}") if x.strip()]
    out = ""
    for sentence in sentences:
        candidate = f"{out} {sentence}".strip()
        if len(candidate) > 160:
            continue
        out = candidate
        if len(out) >= 100:
            break
    if len(out) < 100:  # sem frases que caibam: usa a primeira cortada na palavra
        out = (sentences[0] if sentences else desc)[:157].rsplit(" ", 1)[0].rstrip(",;:.") + "..."
    a["descricao"] = out


def validate(a: Dict[str, Any], kind: str, material: str, source_text: str = "") -> List[str]:
    errors: List[str] = []
    low, high = KINDS[kind]["words"]
    text = full_text(a)
    words = len(text.split())
    if not low <= words <= high:
        errors.append(f"{words} palavras (precisa de {low} a {high})")
    if a.get("area") not in AREAS:
        errors.append("area deve ser amor, familia, trabalho, saude ou geral")
    last = (sections[-1].get("titulo", "") if (sections := a.get("secoes")) else "").lower()
    if "na prática" not in last:
        errors.append("a última seção deve se chamar «Na prática»")
    if not 100 <= len(a.get("descricao", "").strip()) <= 160:
        errors.append(f"descricao com {len(a.get('descricao', '').strip())} caracteres (precisa de 100 a 160)")
    if not 10 <= len(a.get("titulo", "").strip()) <= 65:
        errors.append(f"titulo com {len(a.get('titulo', '').strip())} caracteres (precisa de 10 a 65)")
    if not 40 <= len(a.get("alt_imagem", "").strip()) <= 120:
        errors.append("alt_imagem fora de 40 a 120 caracteres")
    if len(a.get("cena_imagem", "").strip()) < 30:
        errors.append("cena_imagem ausente ou curta demais")
    sections = a.get("secoes", [])
    if not 4 <= len(sections) <= 6:
        errors.append(f"{len(sections)} seções (precisa de 4 a 6)")
    if any(not s.get("paragrafos") for s in sections):
        errors.append("seção sem parágrafos")
    if sum(1 for s in sections if s.get("lista")) > 1:
        errors.append("mais de uma lista")
    if (found := sorted({m.lower() for m in CLICHES.findall(text)})):
        errors.append(f"clichês de texto automático (reescreva): {', '.join(found)}")
    if text.count("—") > 2:
        errors.append("mais de 2 travessões")
    if FATALIST.search(text):
        errors.append(f"linguagem fatalista: {FATALIST.search(text).group(0)}")
    if RISK.search(text):
        errors.append(f"termo que exige revisão humana: {RISK.search(text).group(0)}")
    if (bad := unsupported_numbers(material, text)):
        errors.append(f"números que não estão no material: {', '.join(bad[:5])}")
    if source_text and (spans := copied_spans(source_text, text)):
        errors.append(f"trecho copiado do original: \"{spans[0]}\"")
    return errors


def parse_json(raw: str) -> Optional[Dict[str, Any]]:
    match = re.search(r"\{.*\}", raw or "", re.S)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def write_article(kind: str, material: str, generate: Callable[..., str], style: str,
                  source_text: str = "", attempts: int = 4) -> Dict[str, Any]:
    """Devolve {"ok": True, "article": {...}} ou {"ok": False, "reason": "..."}. `source_text` é o que
    não pode ser copiado (texto da matéria original)."""
    low, high = KINDS[kind]["words"]
    system = RULES.format(alvo=low + 60, maximo=high)
    feedback = ""
    for attempt in range(1, attempts + 1):
        raw = generate(system_prompt=system, user_prompt=f"<material>\n{material}\n</material>\n<estilo>{style}</estilo>{feedback}",
                       temperature=0.5, max_tokens=4000,
                       **({"model": settings.BLOG_MODEL} if settings.BLOG_MODEL else {}))
        article = parse_json(raw)
        if not article:
            return {"ok": False, "reason": "resposta sem JSON válido"}
        if not article.get("relevante", False):
            return {"ok": False, "reason": f"descartado pelo redator: {article.get('motivo', '')[:200]}"}
        fix_description(article)
        errors = validate(article, kind, material, source_text)
        if not errors:
            return {"ok": True, "article": article}
        feedback = f"\n\nSua tentativa anterior foi rejeitada: {'; '.join(errors)}. Reescreva corrigindo isso."
        if attempt == attempts:
            return {"ok": False, "reason": f"reprovado nas travas: {'; '.join(errors)}"}
    return {"ok": False, "reason": "sem resultado"}


def category_for(kind: str, area: str) -> str:
    return AREAS.get(area) or KINDS[kind]["category"]


def slugify(title: str) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", _plain(title)).strip("-")[:80]
    return base.rstrip("-") or "artigo"
