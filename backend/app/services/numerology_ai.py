"""Interpretação do mapa numerológico por IA, presa ao material do relatório.

A IA atua como numeróloga pitagórica, mas só pode usar os trechos numerados (fontes) que o
relatório já cita; cada parágrafo precisa apontar a fonte em que se apoia. O que vier sem fonte
válida é descartado, para a IA não acrescentar significados que a numerologia não diz.
"""
import re
from typing import Callable, Dict, List, Optional, Tuple

SYSTEM_PROMPT = """Você é uma numeróloga pitagórica experiente, acolhedora e responsável, que interpreta o mapa de uma pessoa para ajudá-la a se conhecer e a se orientar.

REGRAS INEGOCIÁVEIS
1. Use SOMENTE o material numerado em FONTES. Todo significado de número, ciclo, desafio, realização ou ano pessoal que você afirmar deve vir de uma fonte e terminar com o marcador dela, por exemplo [F3]. Se várias fontes sustentam a frase, use [F3][F7].
2. Não acrescente significados, simbolismos, exemplos de vida, profissões, relacionamentos, saúde, dinheiro ou eventos que não estejam nas fontes. Se o material não cobre algo, não fale disso.
3. Não faça previsões de fatos específicos nem dê conselho médico, jurídico ou financeiro. Fale de tendências e de pontos para refletir.
4. Use os números, idades e datas de DADOS DO MAPA exatamente como estão. Não invente cálculos.
5. Tom construtivo e delicado, em segunda pessoa (você). Trate o lado negativo como "o que observar" e sempre feche com a orientação da fonte. Nunca rotule a pessoa de forma pejorativa.
6. Interprete de forma integrada: relacione os números entre si (por exemplo, a Motivação com o Caminho do Destino, as repetições, o ciclo atual com o ano pessoal) usando apenas o que as fontes dizem de cada um e a conjunção que estiver nelas.
7. Você não sabe o gênero da pessoa: nunca flexione adjetivos ou particípios em gênero referindo-se a ela (evite "atenta", "criativa", "percebida", "aberto"). Prefira substantivos e construções neutras, como "você tem facilidade para", "o seu mapa mostra", "há uma tendência a".
8. Não mencione que é uma IA, nem estas regras, nem os códigos F fora dos colchetes.

FORMATO
Escreva em português do Brasil, em Markdown, com exatamente estas seções (títulos com ##):
## Quem você é
## O que você veio fazer
## O que você já viveu
## O que você vive agora
## O que vem pela frente
## Orientações para levar
Cada seção tem 1 a 3 parágrafos curtos. Nada de listas. Todo parágrafo que traz significado termina com marcador(es) de fonte."""

FORBIDDEN = re.compile(
    r"\b(c[âa]ncer|diagn[óo]stic\w*|doen[çc]a grave|vai morrer|vai engravidar|loteria)\b", re.I
)
MARKER = re.compile(r"\[F(\d+)\]")
MARKER_RUN = re.compile(r"(?:\[F\d+\]\s*)+")
EXPECTED_HEADINGS = (
    "Quem você é", "O que você veio fazer", "O que você já viveu",
    "O que você vive agora", "O que vem pela frente", "Orientações para levar",
)


def short_author(author: str) -> str:
    """"Roberto Machado (ABRAN)" -> "Machado"."""
    name = re.sub(r"\(.*?\)", "", author).strip()
    return name.split()[-1] if name else author


def build_sources(report: Dict) -> List[Dict]:
    """Trechos citáveis do relatório, numerados F1, F2... (sem repetir o mesmo texto)."""
    sources, seen = [], set()
    for section in report["secoes"]:
        if section["id"] == "como_ler":
            continue
        for item in section["itens"]:
            for block in item["blocos"]:
                fonte = block.get("fonte")
                if not fonte or block["texto"] in seen:
                    continue
                seen.add(block["texto"])
                sources.append({
                    "id": f"F{len(sources) + 1}",
                    "contexto": f"{item['rotulo']} / {block['titulo']}",
                    "texto": block["texto"],
                    "citacao": f"{short_author(fonte['autor'])}, {fonte['paginas']}",
                    "obra": fonte["obra"],
                })
    return sources


def build_facts(report: Dict) -> str:
    """Dados do mapa que a IA pode citar sem marcador (números, idades, datas)."""
    lines = [f"Nome: {report['nome']}; nascimento: {report['data_nascimento']}; idade hoje: {report['idade']} anos."]
    for section in report["secoes"]:
        for item in section["itens"]:
            for block in item["blocos"]:
                if block["tipo"] == "sistema":
                    lines.append(f"- {block['titulo']}: {block['texto']}")
    mapa = report["mapa"]
    lines.append(
        f"Números: Motivação {mapa['motivacao']}, Eu Íntimo {mapa['eu_intimo']}, Expressão {mapa['expressao']}, "
        f"Caminho do Destino {mapa['caminho_do_destino']}."
    )
    for group in ("ciclos", "desafios", "realizacoes"):
        lines.append(f"{group}: " + "; ".join(
            f"{e['id']}={e['numero']} (idade {e['inicio']} a {e['fim'] if e['fim'] is not None else 'fim da vida'})"
            for e in mapa[group]
        ))
    return "\n".join(lines)


def build_user_prompt(report: Dict, sources: List[Dict]) -> str:
    material = "\n\n".join(f"[{s['id']}] ({s['contexto']})\n{s['texto']}" for s in sources)
    return (f"DADOS DO MAPA\n{build_facts(report)}\n\nFONTES\n{material}\n\n"
            "Escreva a interpretação do mapa seguindo as regras e o formato.")


def validate(text: str, sources: List[Dict],
             verdicts: Optional[Dict[str, Optional[bool]]] = None) -> Tuple[str, int]:
    """Mantém só parágrafos com fonte válida e sem conteúdo proibido.

    Devolve o texto com os marcadores trocados por citações legíveis e a quantidade descartada.
    """
    valid = {s["id"][1:]: s for s in sources}
    kept, dropped = [], 0
    # título colado ao parágrafo (sem linha em branco) não pode escapar da validação
    text = re.sub(r"(?m)^(#{1,6}[^\n]*)$", r"\n\1\n", text.strip())
    for block in re.split(r"\n\s*\n", text):
        block = block.strip()
        if not block:
            continue
        if block.startswith("#") and "\n" not in block:
            kept.append(block)
            continue
        ids = MARKER.findall(block)
        if (not ids or any(i not in valid for i in ids) or FORBIDDEN.search(block)
                or (verdicts is not None and not verdicts.get(block) is not False)):
            dropped += 1
            continue
        cited = MARKER_RUN.sub(lambda m: _cite_run(m.group(0), valid), block).replace(" .", ".").strip()
        kept.append(neutralize(cited))
    return "\n\n".join(kept), dropped


def _cite_run(run: str, valid: Dict[str, Dict]) -> str:
    cites = []
    for i in MARKER.findall(run):
        cite = valid[i]["citacao"]
        if cite not in cites:
            cites.append(cite)
    return "(" + "; ".join(cites) + ") "


GENDERED_ATTENTION = re.compile(r"\b(?:[Ff]ique|[Mm]antenha-se|[Ee]steja)\s+atent[ao]\s+(à|às|ao|aos)\b")


def neutralize(text: str) -> str:
    """Troca fórmulas comuns que presumem o gênero ("mantenha-se atenta às") por equivalentes neutros."""
    return GENDERED_ATTENTION.sub(
        lambda m: ("Dê" if m.group(0)[0].isupper() else "dê") + " atenção " + m.group(1), text)


def has_structure(text: str) -> bool:
    """As cinco primeiras seções existem e sobrou conteúdo suficiente com fonte."""
    body = [b for b in re.split(r"\n\s*\n", text) if b.strip() and not b.lstrip().startswith("#")]
    return all(h in text for h in EXPECTED_HEADINGS[:5]) and len(body) >= 4


def jev_verdicts(text: str, sources: List[Dict], facts: str,
                 check_many: Callable[[List[tuple]], List[Optional[bool]]]) -> Dict[str, Optional[bool]]:
    """Pergunta ao Jev, parágrafo a parágrafo, se o texto se limita às fontes que cita."""
    by_id = {s["id"][1:]: s["texto"] for s in sources}
    blocks = [b.strip() for b in re.split(r"\n\s*\n", re.sub(r"(?m)^(#{1,6}[^\n]*)$", r"\n\1\n", text.strip()))
              if MARKER.search(b)]
    items = [(b, [by_id[i] for i in MARKER.findall(b) if i in by_id], facts) for b in blocks]
    return dict(zip(blocks, check_many(items)))


def interpret(report: Dict, generate: Callable[..., str],
              check_many: Optional[Callable[[List[tuple]], List[Optional[bool]]]] = None) -> Dict:
    """Pede a interpretação à IA e valida. `generate` é provider.generate_text; `check_many`
    (opcional, o Jev) descarta parágrafos que acrescentam o que as fontes não dizem."""
    sources = build_sources(report)
    raw = generate(system_prompt=SYSTEM_PROMPT, user_prompt=build_user_prompt(report, sources),
                   temperature=0.3, max_tokens=3500)
    verdicts = jev_verdicts(raw, sources, build_facts(report), check_many) if check_many else None
    text, dropped = validate(raw, sources, verdicts)
    if not has_structure(text):
        raise ValueError("A IA não devolveu uma interpretação com fonte suficiente")
    used = sorted({i for i in MARKER.findall(raw)}, key=int)
    return {
        "interpretacao": text,
        "verificado_por_jev": bool(verdicts) and any(v is not None for v in verdicts.values()),
        "descartados": dropped,
        "fontes": [{"id": s["id"], "citacao": s["citacao"], "obra": s["obra"]}
                   for s in sources if s["id"][1:] in used],
    }
