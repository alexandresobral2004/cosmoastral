"""Mapa numerológico pitagórico no formato de grade (cadeias de redução, pináculos,
desafios, progressão e tabela de ocorrência).

Só entram itens cuja regra foi conferida contra um mapa numerológico de referência
real. Itens sem regra confirmada
(Caráter, Tendências, Temperamento, Fundamento da Vida, Missão da Vida Atual, Saúde,
Espiritualidade, Idade Numerológica e Essência) NÃO são calculados aqui: dependem de
fonte bibliográfica e ficam de fora até serem confirmados.
"""
from datetime import datetime
from typing import Dict, List

from app.services.numerology_calculator import NumerologyCalculator as N

VOWELS = "AEIOU"
KARMIC_NUMBERS = (13, 14, 16, 19)


def reduction_chain(number: int) -> List[int]:
    """49 -> [49, 13, 4]: soma dos dígitos repetida até um dígito, sem parar em números mestres."""
    chain = [number]
    while chain[-1] > 9:
        chain.append(sum(int(d) for d in str(chain[-1])))
    return chain


def _words(full_name: str) -> List[str]:
    return [w for w in N.normalize_name(full_name).split(" ") if w]


def _word_value(word: str, vowels: bool) -> int:
    return sum(
        N.LETTER_TO_NUMBER[c]
        for c in word
        if c in N.LETTER_TO_NUMBER and (c in VOWELS) == vowels
    )


def name_chain(full_name: str, vowels: bool) -> List[int]:
    """Alma (vogais) ou Personalidade (consoantes).

    Cadeia: total das letras, soma dos totais reduzidos de cada nome, depois a redução
    até um dígito. Ex.: 46 -> 19 (7+3+2+7) -> 10 -> 1.
    """
    words = _words(full_name)
    total = sum(_word_value(w, vowels) for w in words)
    per_word = sum(N.reduce_to_single_digit(_word_value(w, vowels), master_numbers=False) for w in words)
    chain = [total]
    for value in reduction_chain(per_word):
        if value != chain[-1]:
            chain.append(value)
    return chain


def life_path_chain(birth_date: datetime) -> List[int]:
    """Dia + mês + soma dos dígitos do ano, sem reduzir antes. Ex.: 20/10/1981 -> 49 -> 13 -> 4."""
    year_digits = sum(int(d) for d in str(birth_date.year))
    return reduction_chain(birth_date.day + birth_date.month + year_digits)


def karmic_numbers(chains: List[List[int]]) -> List[int]:
    found = {n for chain in chains for n in chain if n in KARMIC_NUMBERS}
    return sorted(found)


def digit_occurrences(full_name: str) -> Dict[int, int]:
    """Quantas letras do nome valem cada dígito de 1 a 9."""
    counts = {d: 0 for d in range(1, 10)}
    for word in _words(full_name):
        for c in word:
            if c in N.LETTER_TO_NUMBER:
                counts[N.LETTER_TO_NUMBER[c]] += 1
    return counts


def karmic_lessons(occurrences: Dict[int, int]) -> List[int]:
    """Dígitos que não aparecem no nome."""
    return [d for d, qty in occurrences.items() if qty == 0]


def _reduced_date_parts(birth_date: datetime):
    day = N.reduce_to_single_digit(birth_date.day, master_numbers=False)
    month = N.reduce_to_single_digit(birth_date.month, master_numbers=False)
    year = N.reduce_to_single_digit(birth_date.year, master_numbers=False)
    return day, month, year


def pinnacles(birth_date: datetime) -> List[Dict]:
    """4 pináculos (picos). O 1º termina aos 36 − Caminho de Vida; os demais duram 9 anos.

    O mapa de referência rotula o 4º pico com a idade 59 (ano 2040), como os anteriores.
    """
    day, month, year = _reduced_date_parts(birth_date)
    life_path = reduction_chain(sum(_reduced_date_parts(birth_date)))[-1]
    p1 = N.reduce_to_single_digit(month + day, master_numbers=False)
    p2 = N.reduce_to_single_digit(day + year, master_numbers=False)
    p3 = N.reduce_to_single_digit(p1 + p2, master_numbers=False)
    p4 = N.reduce_to_single_digit(month + year, master_numbers=False)

    first_end = 36 - life_path
    ends = [first_end, first_end + 9, first_end + 18, first_end + 27]
    starts = [0, first_end + 1, first_end + 10, first_end + 19]
    result = []
    for number, start, end in zip((p1, p2, p3, p4), starts, ends):
        result.append({
            "number": number,
            "start_age": start,
            "end_age": end,
            "start_year": birth_date.year + start,
            "end_year": birth_date.year + end,
        })
    return result


def challenges(birth_date: datetime) -> List[int]:
    """4 desafios: |mês−dia|, |dia−ano|, |1º−2º|, |mês−ano|, com mês, dia e ano reduzidos."""
    day, month, year = _reduced_date_parts(birth_date)
    c1 = abs(month - day)
    c2 = abs(day - year)
    return [c1, c2, abs(c1 - c2), abs(month - year)]


def letter_transit(full_name: str, age: int) -> Dict:
    """Letra do nome que rege a idade: cada letra dura tantos anos quanto o seu valor, a partir do 0."""
    elapsed = 0
    for word in _words(full_name):
        for c in word:
            value = N.LETTER_TO_NUMBER.get(c)
            if value is None:
                continue
            if age < elapsed + value:
                return {"letter": c, "number": value}
            elapsed += value
    return {"letter": None, "number": None}


def personal_year(birth_date: datetime, year: int) -> int:
    day, month, _ = _reduced_date_parts(birth_date)
    year_reduced = N.reduce_to_single_digit(year, master_numbers=False)
    return N.reduce_to_single_digit(day + month + year_reduced, master_numbers=False)


def progression(full_name: str, birth_date: datetime, start_year: int, years: int = 5) -> List[Dict]:
    rows = []
    for year in range(start_year, start_year + years):
        age = year - birth_date.year
        rows.append({
            "year": year,
            "physical_age": age,
            "personal_year": personal_year(birth_date, year),
            "letter_transit": letter_transit(full_name, age),
        })
    return rows


def build_grid(full_name: str, birth_date: datetime, start_year: int, years: int = 5) -> Dict:
    soul = name_chain(full_name, vowels=True)
    personality = name_chain(full_name, vowels=False)
    life_path = life_path_chain(birth_date)
    occurrences = digit_occurrences(full_name)
    return {
        "full_name": full_name,
        "birth_date": birth_date.date().isoformat(),
        "soul": soul,
        "personality": personality,
        "life_path": life_path,
        "karmic_numbers": karmic_numbers([soul, personality, life_path]),
        "karmic_lessons": karmic_lessons(occurrences),
        "digit_occurrences": occurrences,
        "pinnacles": pinnacles(birth_date),
        "challenges": challenges(birth_date),
        "progression": progression(full_name, birth_date, start_year, years),
    }
