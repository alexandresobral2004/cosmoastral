"""Relatório numerológico detalhado (passado, presente e futuro) montado a partir de sínteses
das ideias e métodos da obra "Numerologia Pitagórica – Como interpretar o mapa numerológico
natal" (Roberto Machado, ABRAN, 6ª ed.). As sínteses estão em palavras próprias, sem copiar o
texto original; nenhum texto interpretativo é gerado por IA e cada trecho cita a página de origem.

Cálculo conforme o capítulo 3 da obra (págs. 51-59).
"""
import json
import re
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path
from typing import Dict, List, Optional

from app.services import numerology_grid as grid
from app.services import numerology_letters as nl
from app.services import numerology_narrative as nar
from app.services.numerology_calculator import NumerologyCalculator as N

DOCS_DIR = Path(__file__).resolve().parents[2] / "docs" / "numerologia"
BOOK_PATH = DOCS_DIR / "sintese_numerologia_pitagorica.json"
SYMBOLISM_PATH = DOCS_DIR / "sintese_simbolismo_numerico.json"
PAIRS_PATH = DOCS_DIR / "sintese_conjuncoes_e_repeticoes.json"
LETTERS_PATH = DOCS_DIR / "sintese_leitura_do_nome.json"
MASTER = (11, 22)


@lru_cache(maxsize=1)
def load_book() -> Dict:
    with open(BOOK_PATH, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_symbolism() -> Dict:
    with open(SYMBOLISM_PATH, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_pairs() -> Dict:
    with open(PAIRS_PATH, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def load_letters() -> Dict:
    with open(LETTERS_PATH, encoding="utf-8") as f:
        return json.load(f)


# ---------------------------------------------------------------- cálculo (págs. 52-55)

def reduce_keep_master(number: int) -> int:
    """Soma os dígitos até um dígito, parando em 11 ou 22 (pág. 52: não reduzir 11 e 22 no fim da soma)."""
    while number > 9 and number not in MASTER:
        number = sum(int(d) for d in str(number))
    return number


def reduce_single(number: int) -> int:
    while number > 9:
        number = sum(int(d) for d in str(number))
    return number


def _name_total(full_name: str, vowels: bool) -> int:
    """Cada nome é reduzido a 1 dígito antes de somar (pág. 52)."""
    total = 0
    for word in N.normalize_name(full_name).split(" "):
        value = sum(
            N.LETTER_TO_NUMBER[c]
            for c in word
            if c in N.LETTER_TO_NUMBER and (c in "AEIOU") == vowels
        )
        total += reduce_single(value)
    return total


def calculate_map(full_name: str, birth_date: datetime) -> Dict:
    motivation = reduce_keep_master(_name_total(full_name, True))
    inner_self = reduce_keep_master(_name_total(full_name, False))
    expression = reduce_keep_master(_name_total(full_name, True) + _name_total(full_name, False))

    day = reduce_single(birth_date.day)
    month = reduce_single(birth_date.month)
    year = reduce_single(sum(int(d) for d in str(birth_date.year)))
    destiny = reduce_keep_master(day + month + year)

    d1, d2 = abs(day - month), abs(month - year)
    r1 = reduce_keep_master(day + month)
    r2 = reduce_keep_master(day + year)
    first_end = 36 - destiny
    return {
        "motivacao": motivation,
        "eu_intimo": inner_self,
        "expressao": expression,
        "caminho_do_destino": destiny,
        "ciclos": [
            {"id": "C1", "numero": month, "inicio": 0, "fim": 28},
            {"id": "C2", "numero": day, "inicio": 29, "fim": 56},
            {"id": "C3", "numero": year, "inicio": 57, "fim": None},
        ],
        "desafios": [
            {"id": "D1", "numero": d1, "inicio": 0, "fim": 28},
            {"id": "D2", "numero": d2, "inicio": 29, "fim": 56},
            {"id": "DM", "numero": abs(d1 - d2), "inicio": 0, "fim": None},
        ],
        "realizacoes": [
            {"id": "R1", "numero": r1, "inicio": 0, "fim": first_end},
            {"id": "R2", "numero": r2, "inicio": first_end + 1, "fim": first_end + 9},
            {"id": "R3", "numero": reduce_keep_master(r1 + r2), "inicio": first_end + 10, "fim": first_end + 18},
            {"id": "R4", "numero": reduce_keep_master(month + year), "inicio": first_end + 19, "fim": None},
        ],
    }


def personal_year(birth_date: datetime, year: int) -> int:
    """Soma do dia + soma do mês + soma do ano de interesse (pág. 54)."""
    return reduce_keep_master(
        reduce_single(birth_date.day)
        + reduce_single(birth_date.month)
        + reduce_single(sum(int(d) for d in str(year)))
    )


def _birthday_in(birth_date: datetime, year: int) -> date:
    try:
        return date(year, birth_date.month, birth_date.day)
    except ValueError:  # 29/02 em ano não bissexto
        return date(year, 3, 1)


def personal_year_periods(birth_date: datetime, today: date, before: int = 2, after: int = 3) -> List[Dict]:
    """Ano Pessoal vai de aniversário a aniversário (págs. 55 e 59)."""
    current = today.year if today >= _birthday_in(birth_date, today.year) else today.year - 1
    periods = []
    for year in range(current - before, current + after + 1):
        if year < birth_date.year:
            continue
        periods.append({
            "ano": year,
            "numero": personal_year(birth_date, year),
            "inicio": _birthday_in(birth_date, year).isoformat(),
            "fim": _birthday_in(birth_date, year + 1).isoformat(),
            "idade": year - birth_date.year,
            "atual": year == current,
        })
    return periods


def current_age(birth_date: datetime, today: date) -> int:
    return today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))


# ---------------------------------------------------------------- textos (sempre do livro)

def _pages_label(pages: List[int]) -> str:
    """Agrupa só páginas seguidas: [15, 16, 138] -> "pp. 15-16 e 138"."""
    runs: List[List[int]] = []
    for page in sorted(set(pages)):
        if runs and page == runs[-1][-1] + 1:
            runs[-1].append(page)
        else:
            runs.append([page])
    parts = [str(r[0]) if len(r) == 1 else f"{r[0]}-{r[-1]}" for r in runs]
    label = parts[0] if len(parts) == 1 else ", ".join(parts[:-1]) + " e " + parts[-1]
    return ("p. " if len(runs) == 1 and len(runs[0]) == 1 else "pp. ") + label


def _cite(pages: List[int], source: Optional[Dict] = None) -> Dict:
    source = source or load_book()["fonte"]
    return {"obra": source["obra"], "autor": source["autor"], "paginas": _pages_label(pages)}


def vibration_blocks(number: int) -> List[Dict]:
    book = load_book()
    if number == 0:  # só ocorre em desafios; a obra trata o zero em tópico próprio
        concept = book["conceitos"]["desafio_zero"]
        return [{"tipo": "texto", "titulo": "Desafio com Zero", "texto": concept["texto"],
                 "fonte": _cite(concept["paginas"])}]
    key = str(number)
    vn = book["vibracoes"][key]
    blocks = []
    energia = book["energia_cosmica"]["titulos"].get(key)
    palavras = book["palavras_abran"]["palavras"].get(key)
    if palavras:
        blocks.append({"tipo": "palavras", "titulo": f"Palavras-chave do número {number}" + (f" ({energia})" if energia else ""),
                       "texto": palavras, "fonte": _cite([47])})
    for tipo, titulo in (("positivo", "Seus pontos fortes"),
                         ("negativo", "O que observar"),
                         ("orientacao", "Como lidar com isso")):
        if vn.get(tipo):
            blocks.append({"tipo": tipo, "titulo": titulo, "texto": vn[tipo], "fonte": _cite(vn["paginas"])})
    pratica = book.get("pratica_espiritual", {}).get(key)
    if pratica:
        blocks.append({"tipo": "pratica", "titulo": "Prática espiritual", "texto": pratica["texto"],
                       "fonte": _cite(pratica["paginas"])})
    return blocks


def _concept(name: str) -> Dict:
    c = load_book()["conceitos"][name]
    return {"texto": c["texto"], "fonte": _cite(c["paginas"])}


def _cycle_concept(marker: str) -> Optional[Dict]:
    """Síntese do ciclo (C1/C2/C3), págs. 57-58."""
    return load_book()["conceitos"].get(f"ciclo_{marker}") and _concept(f"ciclo_{marker}")


def _period(item: Dict) -> str:
    start, end = item["inicio"], item["fim"]
    if end is None:
        return f"a partir dos {start} anos" if start else "por toda a vida"
    return f"do nascimento aos {end} anos" if start == 0 else f"dos {start} aos {end} anos"


def _status(item: Dict, age: int) -> str:
    if item["fim"] is not None and age > item["fim"]:
        return "passado"
    if age >= item["inicio"] and (item["fim"] is None or age <= item["fim"]):
        return "presente"
    return "futuro"


def dedupe_sections(sections: List[Dict]) -> List[Dict]:
    """Garante que nenhum texto apareça duas vezes no relatório.

    O primeiro lugar mantém o texto completo; as demais ocorrências são retiradas (sem remissões soltas,
    que também cansam a leitura).
    """
    seen: Dict[str, str] = {}
    for section in sections:
        intro = section.get("introducao")
        if intro:
            if intro["texto"] in seen:
                del section["introducao"]
            else:
                seen[intro["texto"]] = section["titulo"]
        for item in section["itens"]:
            kept, where = [], []
            for block in item["blocos"]:
                if block["texto"] not in seen:
                    seen[block["texto"]] = item["rotulo"]
                    kept.append(block)
                elif seen[block["texto"]] not in where:
                    where.append(seen[block["texto"]])
            # o significado completo fica no primeiro lugar; aqui só um aviso curto dentro do bloco do período
            anchor = next((b for b in kept if b["tipo"] == "sistema" and b["titulo"] == "Neste período"), None)
            if where and anchor and item.get("numero") is not None:
                places = "; ".join(f"«{w}»" for w in where)
                anchor["texto"] += f" O significado completo do número {item['numero']} está em {places}."
            item["blocos"] = kept
        # item que só repetiria texto já apresentado some; cada texto fica no primeiro lugar em que aparece
        section["itens"] = [i for i in section["itens"] if i["blocos"]]
    return sections


CYCLE_NAMES = {"C1": "Formativo", "C2": "Produtivo", "C3": "Colheita"}


def _age_range(item: Dict) -> str:
    if item["fim"] is None:
        return "Toda a vida" if item["inicio"] == 0 else f"{item['inicio']}+ anos"
    return f"{item['inicio']}-{item['fim']} anos"


def calculate_unified_map(full_name: str, birth_date: datetime, today: Optional[date] = None) -> Dict:
    """Mapa no formato da tela rápida, mas com o mesmo cálculo do relatório (método da ABRAN).

    Mantém as chaves do mapa antigo (life_path, destiny, soul, pinnacles...) para a tela não mudar,
    e preserva o que o relatório não calcula (aniversário, grade de nascimento).
    """
    today = today or date.today()
    base = N.calculate_full_numerology_map(full_name, birth_date)
    m = calculate_map(full_name, birth_date)
    age = current_age(birth_date, today)

    day, month = reduce_single(birth_date.day), reduce_single(birth_date.month)
    year = reduce_single(sum(int(d) for d in str(birth_date.year)))
    vowels, consonants = _name_total(full_name, True), _name_total(full_name, False)

    def number_info(number: int, raw: int) -> Dict:
        return {"number": number, "raw_total": raw, "is_master": number in MASTER}

    base["life_path"] = {**number_info(m["caminho_do_destino"], day + month + year), "day": birth_date.day,
                         "day_reduced": day, "month": birth_date.month, "month_reduced": month,
                         "year": birth_date.year, "year_reduced": year}
    base["soul"] = number_info(m["motivacao"], vowels)
    base["personality"] = number_info(m["eu_intimo"], consonants)
    base["destiny"] = number_info(m["expressao"], vowels + consonants)
    base["maturity"] = N.calculate_maturity_number(m["caminho_do_destino"], m["expressao"])
    base["pinnacles"] = [{"number": r["numero"], "period": _age_range(r), "start_age": r["inicio"], "end_age": r["fim"]}
                         for r in m["realizacoes"]]
    base["challenges"] = [{"number": d["numero"], "period": _age_range(d), "start_age": d["inicio"], "end_age": d["fim"]}
                          for d in m["desafios"]]
    current = next(p for p in personal_year_periods(birth_date, today, before=0, after=0) if p["atual"])
    ap_raw = day + month + reduce_single(sum(int(d) for d in str(current["ano"])))
    base["personal_year"] = {**number_info(current["numero"], ap_raw), "year": current["ano"]}
    cycle = next(c for c in m["ciclos"] if c["inicio"] <= age and (c["fim"] is None or age <= c["fim"]))
    base["life_cycle"] = {"cycle": CYCLE_NAMES[cycle["id"]], "cycle_number": cycle["numero"], "age": age}
    base["karmic_origins"] = karmic_origins(full_name, birth_date)
    base["karmic_debts"] = sorted(base["karmic_origins"])
    return base


def build_grade(full_name: str, birth_date: datetime, today: date) -> Dict:
    """Mapa em grade (formato do mapa de referência): vibrações, cármicos, realizações, desafios, progressão e ocorrências.

    Só traz o que tem regra conferida (ver numerology_grid); Caráter, Saúde, Essência etc. não entram.
    """
    data = grid.build_grid(full_name, birth_date, today.year - 2, 5)
    core = calculate_map(full_name, birth_date)
    maturity = N.calculate_maturity_number(core["caminho_do_destino"], core["expressao"])["number"]
    return {
        "vibracoes": [
            {"rotulo": "Alma (Motivação)", "cadeia": data["soul"]},
            {"rotulo": "Personalidade (Eu Íntimo)", "cadeia": data["personality"]},
            {"rotulo": "Caminho de Vida (Caminho do Destino)", "cadeia": data["life_path"]},
        ],
        "carmicos": karmic_origins(full_name, birth_date),
        "licoes_carmicas": data["karmic_lessons"],
        "ocorrencias": data["digit_occurrences"],
        "realizacoes": data["pinnacles"],
        "desafios": data["challenges"],
        "progressao": data["progression"],
        "maturidade": maturity,
        # partes reduzidas da data de nascimento (base do losango): mês, dia, ano
        "base": [reduce_single(birth_date.month), reduce_single(birth_date.day),
                 reduce_single(sum(int(d) for d in str(birth_date.year)))],
        "ano_atual": today.year,
    }


def karmic_origins(full_name: str, birth_date: datetime) -> Dict[int, List[str]]:
    """Dívidas cármicas (13, 14, 16, 19) e onde aparecem: em qualquer passo da redução de cada número do mapa.

    Ex.: Caminho de Vida 49 -> 13 -> 4 carrega a 13/4, mesmo que a soma das partes já reduzidas não passe por 13.
    """
    chains = {
        "Motivação": grid.name_chain(full_name, vowels=True),
        "Eu Íntimo": grid.name_chain(full_name, vowels=False),
        "Caminho do Destino": grid.life_path_chain(birth_date),
        "Expressão": grid.reduction_chain(_name_total(full_name, True) + _name_total(full_name, False)),
        "Dia do nascimento": grid.reduction_chain(birth_date.day),
    }
    found: Dict[int, List[str]] = {}
    for label, chain in chains.items():
        for number in chain:
            if number in grid.KARMIC_NUMBERS and label not in found.setdefault(number, []):
                found[number].append(label)
    return {n: labels for n, labels in sorted(found.items())}


def _system(titulo: str, texto: str, tipo: str = "sistema") -> Dict:
    """Texto composto pelo sistema a partir dos dados do mapa; nunca leva citação de livro."""
    return {"tipo": tipo, "titulo": titulo, "texto": texto, "fonte": None}


def _name_items(full_name: str, birth_date: datetime, age: int, book: Dict, keys: Dict,
                role_blocks: Dict[str, List[Dict]], now_block: Optional[Dict]) -> List[Dict]:
    """Um item por nome (todos, não só o primeiro e o último), com o período da vida que as letras dele cobrem."""
    periods = nl.name_periods(full_name, birth_date.year)

    def status(p: Dict) -> str:
        if age > p["fim"]:
            return "já vivido"
        return "em curso" if age >= p["inicio"] else "ainda por vir"

    def span(a: int, b: int) -> str:
        return f"aos {a} anos" if a == b else f"dos {a} aos {b} anos"

    overview = "; ".join(
        f"{p['nome']} (número {p['numero']}): {span(p['inicio'], p['fim'])}, {status(p)}" for p in periods)
    items = [{"rotulo": "Seus nomes ao longo da vida", "numero": None, "blocos": [
        _system("Cada nome, um período", (
            f"As letras do seu nome completo cobrem {periods[-1]['fim'] + 1} anos, na ordem em que aparecem. {overview}.")),
        _system("Como ler", (
            "Cada letra vale tantos anos quanto o seu número e a contagem começa no nascimento. Cada nome é lido pelo "
            "número em que a soma das suas letras se reduz; o que o nome traz vem das palavras e da orientação "
            "dessa vibração, as mesmas do restante do relatório. É uma prática de numerólogos, mas as obras consultadas "
            "não detalham como interpretá-la; por isso o sistema mostra a letra, o número e as palavras-chave, sem acrescentar significado.")),
        *([now_block] if now_block else []),
    ]}]
    for i, p in enumerate(periods):
        letters = "; ".join(f"{t['letra']} ({t['numero']}) {span(t['inicio'], t['fim'])}" for t in p["letras"])
        blocks = [_system("Período do nome", (
            f"{p['nome']} cobre {span(p['inicio'], p['fim'])} ({p['ano_inicio']} a {p['ano_fim']}); situação: "
            f"{status(p)}. Suas letras somam {p['soma']}, reduzidas a {p['numero']}.")),
            _system("Letra a letra", letters + ".")]
        roles = [r for r, here in (("numero_chave", i == 0), ("sobrenome", i == len(periods) - 1)) if here]
        if roles:  # o primeiro e o último nome já trazem o significado da letra-chave, sem repetir o item
            for role in roles:
                blocks += role_blocks[role]
        else:
            blocks += [b for b in vibration_blocks(p["numero"]) if b["tipo"] in ("palavras", "orientacao")]
        tags = {"numero_chave": "número-chave", "sobrenome": "sobrenome"}
        label = f"Nome {i + 1}: {p['nome']} (número {p['numero']})" + "".join(f" · {tags[r]}" for r in roles)
        items.append({"rotulo": label, "numero": p["numero"], "blocos": blocks})
    return items


def _letters_section(full_name: str, birth_date: datetime, age: int, book: Dict) -> Dict:
    data = load_letters()
    src = data["fonte"]
    keys = nl.key_letters(full_name)
    inc = nl.inclusion(full_name)
    roles = data["letras_chave"]

    def number_blocks(number: int) -> List[Dict]:
        return [b for b in vibration_blocks(number) if b["tipo"] in ("palavras", "orientacao")]

    def role_blocks(key: str, number: int) -> List[Dict]:
        return [{"tipo": "texto", "titulo": "O que significa", "texto": roles[key]["texto"], "fonte": _cite(roles[key]["paginas"], src)},
                *number_blocks(number)]

    def role_item(label: str, key: str, number: int, what: str) -> Dict:
        return {"rotulo": label, "numero": number, "blocos": [role_blocks(key, number)[0], _system("No seu nome", what),
                                                                  *number_blocks(number)]}

    pedra, chave, sobre = keys["pedra_angular"], keys["numero_chave"], keys["sobrenome"]
    items = [role_item(f"Pedra angular: a letra {pedra['letra']}", "pedra_angular", pedra["numero"],
                       f"A primeira letra do seu nome é {pedra['letra']}, de valor {pedra['numero']}.")]
    if keys["desejo_instintivo"]:
        vogal = keys["desejo_instintivo"]
        items.append(role_item(f"Desejo instintivo: a vogal {vogal['letra']}", "desejo_instintivo", vogal["numero"],
                               f"A primeira vogal do seu primeiro nome é {vogal['letra']}, de valor {vogal['numero']}."))
    # número-chave (primeiro nome) e sobrenome (último) aparecem dentro de «Nome 1» e do último nome, abaixo
    name_roles = {"numero_chave": role_blocks("numero_chave", chave["numero"]), "sobrenome": role_blocks("sobrenome", sobre["numero"])}

    counts = inc["contagem"]
    inclusion_blocks = []
    if inc["ausentes"]:
        lessons = "; ".join(f"{n} ({nar.keywords(book, n, 2)})" for n in inc["ausentes"])
        inclusion_blocks += [
            {"tipo": "texto", "titulo": "Números ausentes (carma)", "texto": data["inclusao"]["ausentes"]["texto"],
             "fonte": _cite(data["inclusao"]["ausentes"]["paginas"], src)},
            _system("Os seus números ausentes", f"Não aparecem no seu nome: {lessons}."),
        ]
    if inc["ocultas"]:
        hidden = "; ".join(f"{n} ({nar.keywords(book, n, 2)})" for n in inc["ocultas"])
        inclusion_blocks += [
            {"tipo": "texto", "titulo": "Tendências ocultas", "texto": data["inclusao"]["ocultas"]["texto"],
             "fonte": _cite(data["inclusao"]["ocultas"]["paginas"], src)},
            _system("As suas tendências ocultas", f"Aparecem mais de três vezes no seu nome: {hidden}."),
        ]
    plan = nl.planes(counts, data["planos"]["grupos"])
    names = {"fisico": "físico", "mental": "mental", "emocional": "emocional", "intuitivo": "intuitivo"}
    top = ", ".join(names[p] for p in plan["dominantes"])
    meaning = "; ".join(data["planos"]["significado"][p] for p in plan["dominantes"])
    totals = "; ".join(f"{names[k]}: {v}" for k, v in plan["totais"].items())
    inclusion_blocks += [
        {"tipo": "texto", "titulo": "Planos de expressão", "texto": data["planos"]["texto"],
         "fonte": _cite(data["planos"]["paginas"], src)},
        _system("O seu plano mais forte", f"Letras por plano: {totals}. Pesa mais o plano {top}: {meaning}."),
    ]
    items.append({"rotulo": "Tabela de inclusão e planos de expressão", "numero": None, "blocos": inclusion_blocks})

    timeline = nl.letter_timeline(full_name, birth_date.year)
    idx = nl.current_letter(timeline, age)
    now_block = None
    if idx is not None:
        cur = timeline[idx]
        now_block = _system("A letra que rege você agora", (
            f"Aos {age} anos a letra regente é {cur['letra']} (valor {cur['numero']}), do nome {cur['nome']}, "
            f"dos {cur['inicio']} aos {cur['fim']} anos ({cur['ano_inicio']} a {cur['ano_fim']}). "
            f"Palavras do número {cur['numero']}: {nar.keywords(book, cur['numero'], 4)}."))
    items.extend(_name_items(full_name, birth_date, age, book, keys, name_roles, now_block))

    return {"id": "nome", "titulo": "Leitura pelo seu nome, letra a letra", "itens": items}


def build_report(full_name: str, birth_date: datetime, today: Optional[date] = None) -> Dict:
    today = today or date.today()
    mapa = calculate_map(full_name, birth_date)
    age = current_age(birth_date, today)
    book = load_book()
    pairs = load_pairs()
    symbolism = load_symbolism()
    birth_year = birth_date.year
    aviso = (
        "Esta é uma leitura de autoconhecimento: fala de tendências e de pontos para refletir, não de previsões, "
        "e a numerologia não tem comprovação científica. Os textos sintetizam ideias e métodos da obra citada, e quem decide "
        "o que fazer com eles é você. Segundo a própria obra, o mapa respeita o livre-arbítrio e deve ser lido com delicadeza."
    )

    periods = personal_year_periods(birth_date, today, before=2, after=5)
    current_year = next((p["ano"] for p in periods if p["atual"]), today.year)
    for period in periods:
        period["status"] = "presente" if period["atual"] else ("passado" if period["ano"] < current_year else "futuro")
    current_ap = next(p for p in periods if p["atual"])
    recs = nar.recurrences(mapa)

    def number_item(label: str, number: int, lead: Optional[List[Dict]] = None) -> Dict:
        return {"rotulo": label, "numero": number, "blocos": (lead or []) + vibration_blocks(number)}

    glosses = {"Ciclo": "uma das três grandes fases da vida", "Realização": "um momento de construção e conquista",
               "Desafio": "uma lição de aprendizado"}

    def span_block(group_label: str, entry: Dict) -> Dict:
        span = nar._span_label(birth_year, entry["inicio"], entry["fim"])
        gloss = "o Desafio Maior: a lição principal, que vale por toda a vida" if entry["id"] == "DM" else glosses[group_label]
        energy = ("o número 0, que a obra trata à parte (veja abaixo)" if entry["numero"] == 0
                  else f"a energia do número {entry['numero']} ({nar.keywords(book, entry['numero'])})")
        if entry["fim"] is None and entry["inicio"] == 0:
            span = f"por toda a vida (desde {birth_year})"
        return _system("Neste período", f"{group_label} {entry['id']} é {gloss}. Vale {span}, com {energy}.")

    sections: Dict[str, Dict] = {}

    sections["resumo"] = {
        "id": "resumo", "titulo": "O essencial do seu mapa",
        "itens": [{"rotulo": "Em poucas linhas", "numero": None, "blocos": [
            _system(title, text) for title, text in zip(
                ("O eixo do seu mapa", "O que mais se repete", "Onde você está hoje"),
                nar.summary_paragraphs(book, mapa, recs, age, today, birth_year, current_ap))
        ]}],
    }

    sections["personalidade"] = {
        "id": "personalidade", "titulo": "Quem você é: sua personalidade em três níveis",
        "introducao": _concept("motivacao_eu_expressao"),
        "itens": [number_item("Motivação (quem a pessoa é)", mapa["motivacao"]),
                  number_item("Eu Íntimo (o que a pessoa quer na vida)", mapa["eu_intimo"]),
                  number_item("Expressão (o que a pessoa demonstra ser)", mapa["expressao"])],
    }

    conj = nar.conjunction(pairs, mapa["caminho_do_destino"], mapa["motivacao"])
    conj_blocks = [{"tipo": "conjuncao", "titulo": "Quem você é e o que veio fazer, juntos", "texto": conj["texto"],
                    "fonte": _cite(conj["paginas"], pairs["fonte"])}]
    if conj["espiritual"]:
        conj_blocks.append(_system("Prática espiritual", "Como um dos números é 11 ou 22, a leitura usa o 2 ou o 4 "
                                   "correspondente e acrescenta a necessidade de prática espiritual."))
    sections["destino"] = {
        "id": "destino", "titulo": "O caminho que você veio trilhar",
        "introducao": _concept("caminho_do_destino"),
        "itens": [number_item("Caminho do Destino", mapa["caminho_do_destino"]),
                  {"rotulo": f"Caminho do Destino {mapa['caminho_do_destino']} com Motivação {mapa['motivacao']}",
                   "numero": None, "blocos": conj_blocks}],
    }

    sections["nome"] = _letters_section(full_name, birth_date, age, book)

    rule = pairs["repeticao"]
    phases = (("passado", "O que já foi vivido (passado)"), ("presente", "O que você vive agora (presente)"),
              ("futuro", "O que vem pela frente (futuro)"))
    for kind_filter, title in phases:
        itens = []
        for group, label in (("ciclos", "Ciclo"), ("realizacoes", "Realização"), ("desafios", "Desafio")):
            for entry in mapa[group]:
                if _status(entry, age) != kind_filter:
                    continue
                lead = [span_block(label, entry)]
                if group == "ciclos":
                    concept = _cycle_concept(entry["id"])
                    if concept:
                        lead.append({"tipo": "texto", "titulo": "Sobre este ciclo", **concept})
                    found = [r for r in recs if r["periodo"] == entry["id"]]
                    if found:
                        lead.append({"tipo": "repeticao", "titulo": "Números que se repetem neste ciclo",
                                     "texto": "\n".join(nar.repetition_text(book, r) for r in found),
                                     "fonte": _cite(rule["paginas"], pairs["fonte"])})
                item = number_item(f"{label} {entry['id']} – {_period(entry)}", entry["numero"], lead)
                item["periodo"] = {"inicio": entry["inicio"], "fim": entry["fim"]}
                itens.append(item)
        for period in periods:
            if period["status"] != kind_filter:
                continue
            ap = book["anos_pessoais"][str(period["numero"])]
            itens.append({
                "rotulo": f"Ano Pessoal {period['numero']} – de {nar.fmt_date(period['inicio'])} a {nar.fmt_date(period['fim'])}",
                "numero": period["numero"],
                "blocos": [{"tipo": "texto", "titulo": "Ano Pessoal", "texto": ap["texto"], "fonte": _cite(ap["paginas"])}],
            })
        sections[kind_filter] = {"id": kind_filter, "titulo": title, "itens": itens}

    ap_text = book["anos_pessoais"][str(current_ap["numero"])]
    upcoming = [p for p in periods if p["status"] == "futuro"][:5]
    orientations = [b for number in (mapa["caminho_do_destino"], mapa["motivacao"])
                    for b in vibration_blocks(number) if b["tipo"] == "orientacao"]
    orient_items = [
        {"rotulo": f"{label} {number}", "numero": number, "blocos": [b]}
        for (label, number), b in zip((("Orientação do Caminho do Destino", mapa["caminho_do_destino"]),
                                       ("Orientação da Motivação", mapa["motivacao"])), orientations)
    ]
    sections["foco"] = {
        "id": "foco", "titulo": "Seu foco agora e os próximos passos",
        "itens": [
            {"rotulo": f"Seu momento: Ano Pessoal {current_ap['numero']}", "numero": current_ap["numero"], "blocos": [
                _system("Período", f"De {nar.fmt_date(current_ap['inicio'])} a {nar.fmt_date(current_ap['fim'])}, "
                                   f"palavras do ano: {nar.keywords(book, current_ap['numero'], 4)}."),
                {"tipo": "texto", "titulo": "Orientação do ano", "texto": ap_text["texto"], "fonte": _cite(ap_text["paginas"])},
            ]},
            {"rotulo": "Os próximos anos", "numero": None, "blocos": [
                _system("Tendência dos próximos anos pessoais", nar.horizon_text(book, upcoming))]},
            *orient_items,
            {"rotulo": "Para refletir", "numero": None, "blocos": [
                _system("Perguntas para você", nar.reflection_questions(book, mapa, current_ap), tipo="pergunta")]},
        ],
    }

    where: Dict[int, List[str]] = {}
    for label, key in (("Motivação", "motivacao"), ("Eu Íntimo", "eu_intimo"), ("Expressão", "expressao"),
                       ("Caminho do Destino", "caminho_do_destino")):
        where.setdefault(mapa[key], []).append(label)
    symbolic_items = []
    for number, labels in sorted(where.items()):
        entry = symbolism["numeros"].get(str(number))
        if not entry:
            continue
        symbolic_items.append({
            "rotulo": f"Número {number}: " + ", ".join(labels),
            "numero": number,
            "blocos": [{"tipo": "simbolo", "titulo": "Leitura simbólica", "texto": entry["simbolo"],
                        "fonte": _cite(entry["paginas"], symbolism["fonte"])}],
        })
    sections["simbolismo"] = {
        "id": "simbolismo", "titulo": "Leitura simbólica dos seus números",
        "introducao": {"texto": "Complemento de outra tradição (hermética, de base cabalística) sobre o significado simbólico "
                                "dos números. Não altera o cálculo, que segue a numerologia pitagórica."},
        "itens": symbolic_items,
    }

    sections["como_ler"] = {
        "id": "como_ler", "titulo": "Como ler os ciclos, desafios e realizações",
        "itens": [{"rotulo": name_label, "numero": None,
                   "blocos": [{"tipo": "texto", "titulo": name_label, **_concept(name)}]}
                  for name, name_label in (("ciclos", "Ciclos da vida"), ("desafios", "Desafios na vida"),
                                           ("realizacoes", "Realizações na vida"), ("ano_pessoal", "Ano Pessoal"))]
                 + [{"rotulo": "Termos que aparecem neste relatório", "numero": None, "blocos": [
                     _system("O que significa a «vibração» de um número", (
                         "Cada número de 1 a 9 (e os mestres 11 e 22) traz palavras-chave, um lado forte (\"Seus pontos fortes\"), "
                         "um lado a observar (\"O que observar\") e uma orientação (\"Como lidar com isso\"). Quando o relatório "
                         "fala da vibração de um número, é dessa energia que fala.")),
                     _system("Siglas", (
                         "C1, C2 e C3 são os três ciclos da vida; R1 a R4, as quatro realizações; D1, D2 e DM, os desafios (DM é o "
                         "Desafio Maior, que vale por toda a vida). Ano Pessoal é o número do seu ano, de aniversário a aniversário."))]}],
    }

    purposes = {
        "resumo": "O mapa em um relance: o eixo, o que mais se repete e onde você está hoje. Os detalhes e as fontes vêm nas partes seguintes.",
        "personalidade": "Mostra quem você é: o que move você (Motivação), o que você deseja por dentro (Eu Íntimo) e o que demonstra (Expressão), calculados pelo nome de registro.",
        "destino": "Mostra o caminho que você veio trilhar, calculado pela data de nascimento, e como ele conversa com o que você é.",
        "nome": "Mostra o que as letras do seu nome revelam: as letras-chave, os números que faltam ou sobram e o período da vida que cada nome cobre.",
        "passado": "Mostra as fases que você já viveu (ciclos, realizações, desafios e anos pessoais encerrados), para entender de onde vem quem você é hoje.",
        "presente": "Mostra o que está em curso agora: o ciclo, a realização, os desafios e o ano pessoal desta fase da sua vida.",
        "foco": "Reúne o que importa para agora: o ano que você vive, uma visão dos próximos anos e perguntas para refletir. Não traz significados novos.",
        "simbolismo": "Oferece outra leitura, simbólica, dos mesmos números. Não muda o cálculo.",
        "como_ler": "Explica como entender ciclos, desafios, realizações e ano pessoal. Consulte quando um termo parecer estranho.",
    }
    for key, text in purposes.items():
        sections[key]["proposito"] = text

    karma_fonte = json.load(open(DOCS_DIR / "sintese_dividas_carmicas.json", encoding="utf-8"))["fonte"]
    order = ("resumo", "personalidade", "destino", "nome", "passado", "presente", "foco", "simbolismo", "como_ler")
    return {
        "nome": full_name,
        "data_nascimento": birth_date.date().isoformat(),
        "idade": age,
        "metodo": "Cálculo conforme o capítulo 3 da obra citada (págs. 51-59): cada nome reduzido a 1 dígito antes de somar; "
                  "11 e 22 não são reduzidos no fim da soma; Anos Pessoais de aniversário a aniversário. As realizações duram 9 anos cada, como no mapa "
                  "numerológico de referência conferido (a obra, em seu exemplo, conta 10); as dívidas cármicas são lidas em cada passo da redução.",
        "fonte": book["fonte"],
        "nota_metodo": {
            "texto": symbolism["nota_metodo"]["texto"]
            + " Por isso este relatório mantém a tabela pitagórica para calcular e usa outras tradições apenas como leitura simbólica.",
            "fonte": _cite(symbolism["nota_metodo"]["paginas"], symbolism["nota_metodo"]),
        },
        "aviso": aviso,
        "capa": {"destaques": [
            {"chave": key, "rotulo": label, "numero": mapa[key],
             "palavras": nar.keywords(book, mapa[key], 3)}
            for label, key in (("Caminho do Destino", "caminho_do_destino"), ("Motivação", "motivacao"),
                               ("Eu Íntimo", "eu_intimo"), ("Expressão", "expressao"))
        ]},
        "mapa": mapa,
        "grade": build_grade(full_name, birth_date, today),
        # obras que só aparecem fora das seções (dívidas cármicas), para a lista de obras citadas
        "obras_extras": ([{"obra": karma_fonte["obra"], "autor": karma_fonte["autor"]}]
                         if karmic_origins(full_name, birth_date) else []),
        "secoes": dedupe_sections([sections[key] for key in order]),
    }
