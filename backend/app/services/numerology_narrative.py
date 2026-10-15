"""Composição dos textos de ligação do relatório numerológico.

Tudo aqui é montado por modelos de frase fixos, sem IA: os números e as palavras-chave vêm do
mapa e das sínteses da obra, e cada frase só reorganiza esses dados. Textos feitos pelo sistema
são marcados como tal (tipo "sistema" ou "pergunta") e nunca recebem citação de livro.
"""
from datetime import date
from typing import Dict, List, Optional

MASTER_BASE = {11: 2, 22: 4}
LEVELS = {2: "duplicidade", 3: "triplicidade", 4: "quadruplicidade"}
PERIODS = (
    ("C1", "primeiro ciclo", 0, 28),
    ("C2", "segundo ciclo", 29, 56),
    ("C3", "terceiro ciclo", 57, None),
)


def fmt_date(iso: str) -> str:
    year, month, day = iso.split("-")
    return f"{day}/{month}/{year}"


def keywords(book: Dict, number: int, limit: int = 3) -> str:
    """Primeiras palavras-chave padronizadas do número (para 11 e 22, as do 2 e do 4)."""
    if number == 0:  # o zero não é vibração comum: a obra o trata em tópico próprio
        return "tratado à parte pela obra"
    words = book["palavras_abran"]["palavras"]
    base = MASTER_BASE.get(number, number)
    items = [w.strip() for w in words[str(base)].split(",") if w.strip()]
    text = ", ".join(items[:limit])
    return text + (" e prática espiritual" if number in MASTER_BASE else "")


def _span_label(birth_year: int, start: int, end: Optional[int]) -> str:
    if end is None:
        return f"a partir dos {start} anos (desde {birth_year + start})"
    return f"dos {start} aos {end} anos ({birth_year + start} a {birth_year + end})"


def _overlaps(item: Dict, start: int, end: Optional[int]) -> bool:
    item_end = item["fim"] if item["fim"] is not None else 10 ** 6
    return item["inicio"] <= (end if end is not None else 10 ** 6) and item_end >= start


def recurrences(mapa: Dict) -> List[Dict]:
    """Números que se repetem num mesmo período da vida (obra, pp. 63-64).

    Fixos: Caminho do Destino, Motivação, Eu Íntimo, Expressão e Desafio Maior.
    Cíclicos: o ciclo, o desafio e as realizações que cobrem o período.
    """
    desafios = {d["id"]: d for d in mapa["desafios"]}
    fixed = [
        ("Caminho do Destino", mapa["caminho_do_destino"]),
        ("Motivação", mapa["motivacao"]),
        ("Eu Íntimo", mapa["eu_intimo"]),
        ("Expressão", mapa["expressao"]),
        ("Desafio Maior", desafios["DM"]["numero"]),
    ]
    found = []
    for period_id, _, start, end in PERIODS:
        sources = list(fixed)
        cycle = next(c for c in mapa["ciclos"] if c["id"] == period_id)
        sources.append((f"Ciclo {period_id}", cycle["numero"]))
        challenge = desafios.get("D" + period_id[1])
        if challenge:
            sources.append((f"Desafio {challenge['id']}", challenge["numero"]))
        for r in mapa["realizacoes"]:
            if _overlaps(r, start, end):
                sources.append((f"Realização {r['id']}", r["numero"]))
        by_number: Dict[int, List[str]] = {}
        for label, number in sources:
            if number:
                by_number.setdefault(number, []).append(label)
        for number, labels in sorted(by_number.items()):
            if len(labels) >= 2:
                found.append({
                    "periodo": period_id, "numero": number, "vezes": len(labels),
                    "nivel": LEVELS.get(len(labels), "quintuplicidade ou mais"),
                    "origens": labels, "inicio": start, "fim": end,
                })
    return found


def conjunction(pairs: Dict, cd: int, mo: int) -> Dict:
    """Frase da conjunção Caminho do Destino × Motivação (obra, pp. 78-80)."""
    a, b = sorted((MASTER_BASE.get(cd, cd), MASTER_BASE.get(mo, mo)))
    entry = pairs["pares"][f"{a}-{b}"]
    return {"texto": entry["texto"], "paginas": entry["paginas"], "espiritual": cd in MASTER_BASE or mo in MASTER_BASE}


def repetition_text(book: Dict, rec: Dict) -> str:
    where = ", ".join(rec["origens"])
    text = (f"O {rec['numero']} se repete {rec['vezes']} vezes neste período ({where}): é uma vivência acentuada "
            f"dessa vibração ({keywords(book, rec['numero'])}).")
    if rec["vezes"] >= 3:
        text += " Como são três vezes ou mais, vale cuidar para não exagerar na prática dela, pois o excesso inclina para o lado negativo."
    else:
        text += " Em duplicidade, a leitura se apoia no lado positivo da vibração."
    return text


def summary_paragraphs(book: Dict, mapa: Dict, recs: List[Dict], age: int, today: date,
                       birth_year: int, current: Dict) -> List[str]:
    cd, mo, eu, ex = (mapa[k] for k in ("caminho_do_destino", "motivacao", "eu_intimo", "expressao"))
    first = (f"O eixo do seu mapa é o Caminho do Destino {cd} ({keywords(book, cd)}): o que você veio fazer aqui. "
             f"Você o vive a partir de uma Motivação {mo} ({keywords(book, mo)}), que é quem você é por dentro. "
             f"O seu Eu Íntimo {eu} ({keywords(book, eu)}) mostra o que você quer da vida, e a sua Expressão {ex} "
             f"({keywords(book, ex)}) é o que as pessoas enxergam.")
    if recs:
        top = max(recs, key=lambda r: (r["vezes"], -r["inicio"]))
        span = _span_label(birth_year, top["inicio"], top["fim"])
        second = (f"O que mais se repete no seu mapa é o {top['numero']} ({keywords(book, top['numero'])}), "
                  f"{top['vezes']} vezes {span}. Isso indica uma fase de vivência acentuada dessa vibração.")
    else:
        second = ("Nenhum número se repete dentro do mesmo período da vida, então nenhuma vibração se sobrepõe às outras: "
                  "o seu mapa é distribuído entre várias qualidades.")
    cycle = next(c for c in mapa["ciclos"] if c["inicio"] <= age and (c["fim"] is None or age <= c["fim"]))
    real = next(r for r in mapa["realizacoes"] if r["inicio"] <= age and (r["fim"] is None or age <= r["fim"]))
    third = (f"Hoje, aos {age} anos, você está no ciclo {cycle['id']} (vibração {cycle['numero']}), na realização "
             f"{real['id']} (vibração {real['numero']}) e no Ano Pessoal {current['numero']}, "
             f"de {fmt_date(current['inicio'])} a {fmt_date(current['fim'])}.")
    return [first, second, third]


def reflection_questions(book: Dict, mapa: Dict, current: Dict) -> str:
    cd, mo, ap = mapa["caminho_do_destino"], mapa["motivacao"], current["numero"]
    return "\n".join([
        f"Em que situações da sua vida hoje aparecem {keywords(book, cd, 2)} (o seu Caminho do Destino), e em quais você ainda evita?",
        f"O Ano Pessoal {ap} ({keywords(book, ap, 2)}) pede de você até {fmt_date(current['fim'])}: começar, manter ou encerrar o quê?",
        f"Qual ponto do 'o que observar' da sua Motivação {mo} você reconhece em si, e que pequeno passo poderia equilibrá-lo?",
    ])


def horizon_text(book: Dict, periods: List[Dict]) -> str:
    """Tendência dos próximos anos pessoais, de aniversário a aniversário."""
    parts = [f"{fmt_date(p['inicio'])}: Ano Pessoal {p['numero']} ({keywords(book, p['numero'], 2)})" for p in periods]
    return "; ".join(parts) + "."
