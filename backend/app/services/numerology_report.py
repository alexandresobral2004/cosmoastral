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

from app.services import numerology_narrative as nar
from app.services.numerology_calculator import NumerologyCalculator as N

DOCS_DIR = Path(__file__).resolve().parents[2] / "docs" / "numerologia"
BOOK_PATH = DOCS_DIR / "sintese_numerologia_pitagorica.json"
SYMBOLISM_PATH = DOCS_DIR / "sintese_simbolismo_numerico.json"
PAIRS_PATH = DOCS_DIR / "sintese_conjuncoes_e_repeticoes.json"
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
            {"id": "R2", "numero": r2, "inicio": first_end + 1, "fim": first_end + 10},
            {"id": "R3", "numero": reduce_keep_master(r1 + r2), "inicio": first_end + 11, "fim": first_end + 20},
            {"id": "R4", "numero": reduce_keep_master(month + year), "inicio": first_end + 21, "fim": None},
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
        blocks.append({"tipo": "palavras", "titulo": f"Palavras da Vibração {number}" + (f" ({energia})" if energia else ""),
                       "texto": palavras, "fonte": _cite([47])})
    for tipo, titulo in (("positivo", "Seus pontos fortes (polaridade positiva)"),
                         ("negativo", "O que observar, nas entrelinhas (polaridade negativa)"),
                         ("orientacao", "Como lidar (orientação)")):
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


def _system(titulo: str, texto: str, tipo: str = "sistema") -> Dict:
    """Texto composto pelo sistema a partir dos dados do mapa; nunca leva citação de livro."""
    return {"tipo": tipo, "titulo": titulo, "texto": texto, "fonte": None}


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

    def span_block(group_label: str, entry: Dict) -> Dict:
        span = nar._span_label(birth_year, entry["inicio"], entry["fim"])
        return _system("Neste período", f"{group_label} {entry['id']}, vibração {entry['numero']} "
                       f"({nar.keywords(book, entry['numero'])}), {span}.")

    sections: Dict[str, Dict] = {}

    sections["resumo"] = {
        "id": "resumo", "titulo": "O essencial do seu mapa",
        "itens": [{"rotulo": "Em poucas linhas", "numero": None, "blocos": [
            _system("Resumo", text) for text in nar.summary_paragraphs(book, mapa, recs, age, today, birth_year, current_ap)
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
                    for rec in (r for r in recs if r["periodo"] == entry["id"]):
                        lead.append({"tipo": "repeticao", "titulo": f"Repetição neste ciclo: {rec['nivel']}",
                                     "texto": nar.repetition_text(book, rec), "fonte": _cite(rule["paginas"], pairs["fonte"])})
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
                                           ("realizacoes", "Realizações na vida"), ("ano_pessoal", "Ano Pessoal"))],
    }

    order = ("resumo", "personalidade", "destino", "passado", "presente", "futuro", "foco", "simbolismo", "como_ler")
    return {
        "nome": full_name,
        "data_nascimento": birth_date.date().isoformat(),
        "idade": age,
        "metodo": "Cálculo conforme o capítulo 3 da obra citada (págs. 51-59): cada nome reduzido a 1 dígito antes de somar; "
                  "11 e 22 não são reduzidos no fim da soma; Anos Pessoais de aniversário a aniversário.",
        "fonte": book["fonte"],
        "nota_metodo": {
            "texto": symbolism["nota_metodo"]["texto"]
            + " Por isso este relatório mantém a tabela pitagórica para calcular e usa outras tradições apenas como leitura simbólica.",
            "fonte": _cite(symbolism["nota_metodo"]["paginas"], symbolism["nota_metodo"]),
        },
        "aviso": aviso,
        "mapa": mapa,
        "secoes": [sections[key] for key in order],
    }
