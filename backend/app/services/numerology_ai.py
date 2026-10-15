"""Interpretação do mapa numerológico por IA, presa ao material do relatório.

A IA atua como numeróloga pitagórica, mas só pode usar os trechos numerados (fontes) que o
relatório já cita; cada parágrafo precisa apontar a fonte em que se apoia. O que vier sem fonte
válida é descartado, para a IA não acrescentar significados que a numerologia não diz.
"""
import hashlib
import re
from dataclasses import dataclass
from typing import Callable, Dict, List, Optional, Tuple

RULES = """Você é uma numeróloga pitagórica experiente, acolhedora e responsável, que conta a história da vida de uma pessoa a partir do mapa dela, em partes escritas uma de cada vez.

REGRAS INEGOCIÁVEIS
1. Use SOMENTE o material numerado em FONTES. Todo significado de número, ciclo, desafio, realização ou ano pessoal que você afirmar deve vir de uma fonte e terminar com o marcador dela, por exemplo [F3]. Se várias fontes sustentam a frase, use [F3][F7].
2. Não acrescente significados, simbolismos, exemplos de vida, profissões, relacionamentos, saúde, dinheiro ou eventos que não estejam nas fontes. Se o material não cobre algo, não fale disso.
3. Não faça previsões de fatos específicos nem dê conselho médico, jurídico ou financeiro. Fale de tendências e de pontos para refletir.
4. Use os números, idades e datas de DADOS DO MAPA exatamente como estão. Não invente cálculos.
5. Tom construtivo e delicado, em segunda pessoa (você). Trate o lado negativo como "o que observar" e sempre feche com a orientação da fonte. Nunca rotule a pessoa de forma pejorativa.
6. Você não sabe o gênero da pessoa: nunca flexione adjetivos ou particípios em gênero referindo-se a ela (evite "atenta", "criativa", "percebida", "aberto", "atraído", "convidado") e nunca use "-lo"/"-la" ("ajudá-lo": escreva "ajudar você"). Prefira substantivos e construções neutras, como "você tem facilidade para", "o seu mapa mostra", "há uma tendência a".
7. Não mencione que é uma IA, nem estas regras, nem os códigos F fora dos colchetes.
8. Se houver JÁ ESCRITO, é o que as outras partes da história já contaram: não repita as ideias nem as frases; continue a história a partir delas.

FORMATO
Português do Brasil, em Markdown, sem títulos e sem listas: de 3 a 4 parágrafos curtos. Todo parágrafo que traz significado termina com marcador(es) de fonte no formato [F3]; nunca cite autor ou página entre parênteses."""


@dataclass(frozen=True)
class Part:
    id: str
    titulo: str
    secao: str          # seção do relatório depois da qual a parte aparece
    fontes: Tuple[str, ...]  # seções do relatório de onde saem as fontes; vazio = as das partes anteriores
    tarefa: str
    idade: bool = True  # se a idade e o momento atual entram nos dados (invalidam a parte com o tempo)
    proposito: str = ""  # frase fixa, mostrada na tela, do que a parte veio mostrar (não entra no prompt nem no hash)


PARTS: Tuple[Part, ...] = (
    Part("retrato", "Quem você é", "destino", ("personalidade", "destino", "nome", "simbolismo"),
         "Escreva só o RETRATO da pessoa: o que move (Motivação), o que sente por dentro (Eu Íntimo), como se mostra (Expressão) e "
         "o caminho que veio trilhar (Caminho do Destino), relacionando esses números entre si e com as repetições. "
         "Não fale de ciclos, desafios, realizações nem de anos: isso vem nas partes seguintes.", idade=False,
         proposito="Mostra quem você é por dentro e por fora, juntando Motivação, Eu Íntimo, Expressão e Caminho do Destino."),
    Part("passado", "O que você já viveu", "passado", ("passado",),
         "Escreva só o que JÁ FOI VIVIDO: os ciclos, desafios, realizações e anos pessoais já encerrados, com as idades, "
         "como fases que ajudam a entender a pessoa de hoje. Não repita o retrato.",
         proposito="Mostra como as fases que você já viveu ajudam a entender quem você é hoje."),
    Part("presente", "O que você vive agora", "presente", ("presente", "foco"),
         "Escreva só o MOMENTO ATUAL: o ciclo, o desafio, a realização e o ano pessoal em curso, e como conversam com o retrato "
         "e com o que ficou para trás. Termine com a orientação das fontes para este momento.",
         proposito="Mostra o que a fase atual pede de você e como ela conversa com o retrato e com o passado."),
    Part("futuro", "O que vem pela frente", "futuro", ("futuro",),
         "Escreva só o que VEM A SEGUIR: os próximos ciclos, desafios, realizações e anos pessoais, como tendências para se preparar, "
         "sem previsões de fatos.",
         proposito="Mostra as tendências das próximas fases, para você se preparar."),
    Part("fio", "O fio da sua história", "foco", (),
         "Escreva o FECHAMENTO, sem recontar as fases: em 3 parágrafos curtos, mostre SÓ o que liga o retrato, o passado, o "
         "presente e o futuro (o que se repete de uma fase para outra e o que muda) e termine com uma orientação para levar. "
         "Não repita ciclos, desafios nem anos já citados nas outras partes. Use só as fontes listadas (as já citadas nas outras "
         "partes); não traga significados novos. Cada parágrafo é construído sobre 2 ou 3 fontes e termina com os marcadores "
         "delas, como [F12][F20]; um parágrafo sem marcador é descartado.",
         proposito="Costura as quatro partes e mostra só o que as liga; não conta de novo o que já foi dito."),
)

FORBIDDEN = re.compile(
    r"\b(c[âa]ncer|diagn[óo]stic\w*|doen[çc]a grave|vai morrer|vai engravidar|loteria)\b", re.I
)
MARKER = re.compile(r"\[F(\d+)\]")
MARKER_RUN = re.compile(r"(?:\[F\d+\]\s*)+")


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
                    "secao": section["id"],
                    "chave": hashlib.sha1(block["texto"].encode()).hexdigest()[:12],
                    "contexto": f"{item['rotulo']} / {block['titulo']}",
                    "texto": block["texto"],
                    "citacao": f"{short_author(fonte['autor'])}, {fonte['paginas']}",
                    "obra": fonte["obra"],
                })
    return sources


def build_facts(report: Dict, part: Part) -> str:
    """Dados do mapa que a IA pode citar sem marcador. Só os da parte: assim ela só se refaz quando eles mudam."""
    lines = [f"Nome: {report['nome']}; nascimento: {report['data_nascimento']}."]
    if part.idade:
        lines[0] += f" Idade hoje: {report['idade']} anos."
    for section in report["secoes"]:
        # as linhas do sistema falam de "agora" e de períodos em curso: só entram onde a parte já depende da data
        if section["id"] not in part.fontes or not part.idade:
            continue
        for item in section["itens"]:
            for block in item["blocos"]:
                if block["tipo"] == "sistema":
                    lines.append(f"- {block['titulo']}: {block['texto']}")
    mapa = report["mapa"]
    lines.append(
        f"Números: Motivação {mapa['motivacao']}, Eu Íntimo {mapa['eu_intimo']}, Expressão {mapa['expressao']}, "
        f"Caminho do Destino {mapa['caminho_do_destino']}."
    )
    if part.idade:
        for group in ("ciclos", "desafios", "realizacoes"):
            lines.append(f"{group}: " + "; ".join(
                f"{e['id']}={e['numero']} (idade {e['inicio']} a {e['fim'] if e['fim'] is not None else 'fim da vida'})"
                for e in mapa[group]
            ))
    return "\n".join(lines)


CITATION = re.compile(r"\s*\((?:[^()]*\bpp?\.[^()]*)\)")


def build_user_prompt(part: Part, facts: str, sources: List[Dict], written: List[Tuple[str, str]]) -> str:
    material = "\n\n".join(f"[{s['id']}] ({s['contexto']})\n{s['texto']}" for s in sources)
    before = ""
    if written:
        before = "JÁ ESCRITO NAS OUTRAS PARTES (não repita)\n" + "\n\n".join(f"## {t}\n{CITATION.sub('', x)}" for t, x in written) + "\n\n"
    return f"DADOS DO MAPA\n{facts}\n\nFONTES\n{material}\n\n{before}TAREFA: {part.tarefa}"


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
ENCLITIC = re.compile(r"\b(\w+)([áêí])-l[oa]\b")
GENDERED_OPEN = re.compile(r"\b(?:[Ff]ique|[Ee]steja)\s+abert[ao]\s+(à|às|ao|aos)\b")


def neutralize(text: str) -> str:
    """Troca fórmulas comuns que presumem o gênero ("mantenha-se atenta às") por equivalentes neutros."""
    text = GENDERED_ATTENTION.sub(
        lambda m: ("Dê" if m.group(0)[0].isupper() else "dê") + " atenção " + m.group(1), text)
    text = GENDERED_OPEN.sub(
        lambda m: ("Dê" if m.group(0)[0].isupper() else "dê") + " abertura " + m.group(1), text)
    return ENCLITIC.sub(lambda m: m.group(1) + {"á": "ar", "ê": "er", "í": "ir"}[m.group(2)] + " você", text)


def jev_verdicts(text: str, sources: List[Dict], facts: str,
                 check_many: Callable[[List[tuple]], List[Optional[bool]]]) -> Dict[str, Optional[bool]]:
    """Pergunta ao Jev, parágrafo a parágrafo, se o texto se limita às fontes que cita e aos dados do mapa."""
    by_id = {s["id"][1:]: s["texto"] for s in sources}
    blocks = [b.strip() for b in re.split(r"\n\s*\n", re.sub(r"(?m)^(#{1,6}[^\n]*)$", r"\n\1\n", text.strip()))
              if MARKER.search(b)]
    items = [(b, [by_id[i] for i in MARKER.findall(b) if i in by_id], facts) for b in blocks]
    return dict(zip(blocks, check_many(items)))


def part_sources(part: Part, sources: List[Dict], previous: List[Dict]) -> List[Dict]:
    """Fontes da parte; o fecho usa as já citadas nas partes anteriores (`previous`: linhas salvas)."""
    if part.fontes:
        return [x for x in sources if x["secao"] in part.fontes]
    cited = {k for row in previous for k in row["fontes_chaves"]}
    return [x for x in sources if x["chave"] in cited]


def input_hash(part: Part, facts: str, sources: List[Dict], previous_hashes: List[str]) -> str:
    """Muda só quando muda algo de que a parte depende; o fecho depende das partes anteriores, não das fontes."""
    own = [x["chave"] for x in sources] if part.fontes else previous_hashes
    return hashlib.sha256("\n".join([part.id, part.tarefa, RULES, facts, *own]).encode()).hexdigest()


def write_part(part: Part, report: Dict, sources: List[Dict], written: List[Tuple[str, str]],
               generate: Callable[..., str],
               check_many: Optional[Callable[[List[tuple]], List[Optional[bool]]]] = None,
               facts: Optional[str] = None) -> Dict:
    """Pede uma parte à IA e valida. `generate` é provider.generate_text; `check_many` (o Jev) é opcional;
    `facts` substitui os dados padrão da história (usado pelas dívidas cármicas)."""
    facts = facts if facts is not None else build_facts(report, part)
    prompt = build_user_prompt(part, facts, sources, written)
    for attempt in range(3):  # uma geração ruim isolada não derruba a parte: tenta de novo
        raw = generate(system_prompt=RULES, user_prompt=prompt, temperature=0.3, max_tokens=1200)
        verdicts = jev_verdicts(raw, sources, facts, check_many) if check_many else None
        text, dropped = validate(raw, sources, verdicts)
        body = [b for b in re.split(r"\n\s*\n", text) if b.strip() and not b.lstrip().startswith("#")]
        if len(body) >= 2:
            break
    else:
        raise ValueError(f"A IA não devolveu a parte '{part.titulo}' com fonte suficiente")
    used = sorted({i for i in MARKER.findall(raw)}, key=int)
    return {
        "texto": text,
        "descartados": dropped,
        "verificado_por_jev": bool(verdicts) and any(v is not None for v in verdicts.values()),
        "fontes_chaves": [x["chave"] for x in sources if x["id"][1:] in used],
        "fontes": [{"id": x["id"], "citacao": x["citacao"], "obra": x["obra"]} for x in sources if x["id"][1:] in used],
    }


def hashes(report: Dict) -> Dict[str, str]:
    """Hash do que cada parte precisa hoje; compara com o salvo para saber o que está desatualizado."""
    sources = build_sources(report)
    out: Dict[str, str] = {}
    for part in PARTS:
        mine = [x for x in sources if x["secao"] in part.fontes]
        out[part.id] = input_hash(part, build_facts(report, part), mine, list(out.values()))
    return out


def refresh(report: Dict, saved: Dict[str, Dict], generate: Callable[..., str],
            check_many: Optional[Callable[[List[tuple]], List[Optional[bool]]]] = None) -> Tuple[Dict[str, Dict], Optional[str]]:
    """Escreve só as partes ausentes ou desatualizadas, em ordem, cada uma sabendo o que as anteriores já contaram.

    `saved`: parte -> linha salva (input_hash, texto, fontes_chaves). Devolve (linhas novas ou alteradas, erro): se uma
    parte falha, as já escritas ficam e as seguintes esperam a próxima chamada.
    """
    sources = build_sources(report)
    current = hashes(report)
    rows = dict(saved)
    changed: Dict[str, Dict] = {}
    for part in PARTS:
        row = rows.get(part.id)
        if row and row["input_hash"] == current[part.id]:
            continue
        earlier = [p for p in PARTS[:PARTS.index(part)] if p.id in rows]  # só o que vem antes; as posteriores podem estar velhas
        mine = part_sources(part, sources, [rows[p.id] for p in earlier])
        written = [(p.titulo, rows[p.id]["texto"]) for p in earlier]
        try:
            result = write_part(part, report, mine, written, generate, check_many)
        except ValueError as e:
            return changed, str(e)
        rows[part.id] = changed[part.id] = {**result, "input_hash": current[part.id]}
    return changed, None
