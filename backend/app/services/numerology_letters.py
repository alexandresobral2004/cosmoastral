"""Leitura da vida pelas letras do nome (tabela pitagórica).

Letras-chave, tabela de inclusão e planos de expressão seguem "Numerologia Fácil" (R. M. Azevedo);
o trânsito de letras (cada letra rege tantos anos quanto o seu valor, a partir do nascimento) é prática
de numerólogos verificada em um mapa de referência, mas as obras consultadas não detalham sua leitura.
"""
from typing import Dict, List, Optional

from app.services.numerology_calculator import NumerologyCalculator as N

VOWELS = "AEIOU"
PARTICLES = {"DA", "DE", "DO", "DAS", "DOS", "DI", "DU", "DEL", "LA", "VAN", "VON"}


def reduce_single(number: int) -> int:
    while number > 9:
        number = sum(int(d) for d in str(number))
    return number


def _words(full_name: str) -> List[str]:
    return [w for w in N.normalize_name(full_name).split(" ") if w]


def _value(word: str) -> int:
    return sum(N.LETTER_TO_NUMBER[c] for c in word if c in N.LETTER_TO_NUMBER)


def key_letters(full_name: str) -> Dict:
    words = _words(full_name)
    first = words[0]
    vowel = next((c for c in first if c in VOWELS), None)
    surname = [words[-1]]
    if len(words) > 2 and words[-2] in PARTICLES:
        surname.insert(0, words[-2])
    return {
        "pedra_angular": {"letra": first[0], "numero": N.LETTER_TO_NUMBER[first[0]]},
        "desejo_instintivo": {"letra": vowel, "numero": N.LETTER_TO_NUMBER[vowel]} if vowel else None,
        "numero_chave": {"nome": first, "numero": reduce_single(_value(first))},
        "sobrenome": {"nome": " ".join(w.capitalize() for w in surname),
                      "numero": reduce_single(sum(reduce_single(_value(w)) for w in surname))},
    }


def inclusion(full_name: str) -> Dict:
    counts = {d: 0 for d in range(1, 10)}
    for word in _words(full_name):
        for c in word:
            if c in N.LETTER_TO_NUMBER:
                counts[N.LETTER_TO_NUMBER[c]] += 1
    return {
        "contagem": counts,
        "ausentes": [d for d, q in counts.items() if q == 0],
        "ocultas": [d for d, q in counts.items() if q > 3],
    }


def planes(counts: Dict[int, int], groups: Dict[str, List[int]]) -> Dict:
    totals = {name: sum(counts[n] for n in numbers) for name, numbers in groups.items()}
    top = max(totals.values())
    return {"totais": totals, "dominantes": [name for name, total in totals.items() if total == top]}


def letter_timeline(full_name: str, birth_year: int) -> List[Dict]:
    """Letras do nome em ordem, cada uma regendo tantos anos quanto o seu valor, desde a idade 0."""
    timeline, age = [], 0
    for word in _words(full_name):
        for c in word:
            value = N.LETTER_TO_NUMBER.get(c)
            if value is None:
                continue
            timeline.append({"letra": c, "numero": value, "nome": word.capitalize(),
                             "inicio": age, "fim": age + value - 1,
                             "ano_inicio": birth_year + age, "ano_fim": birth_year + age + value - 1})
            age += value
    return timeline


def current_letter(timeline: List[Dict], age: int) -> Optional[int]:
    return next((i for i, t in enumerate(timeline) if t["inicio"] <= age <= t["fim"]), None)
