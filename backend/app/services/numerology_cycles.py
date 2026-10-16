"""
Ciclos numerológicos pessoais: Ano, Mês e Dia Pessoal e Dia Universal.

Método (pitagórico): a redução por raiz digital é aditiva, então somar as partes
reduzidas ou todos os dígitos dá o mesmo número de 1 a 9. A única diferença está nos
mestres (11, 22, 33): cada ciclo guarda o valor com mestre (`number`) e o reduzido
(`reduced`), e os ciclos seguintes encadeiam sempre pelo reduzido.
"""
from datetime import date
from typing import Any, Dict

from app.services.numerology_calculator import NumerologyCalculator

_reduce = NumerologyCalculator.reduce_to_single_digit


def _cycle(total: int) -> Dict[str, Any]:
    number = _reduce(total, master_numbers=True)
    reduced = _reduce(total, master_numbers=False)
    return {
        "number": number,
        "reduced": reduced,
        "raw_total": total,
        "is_master": number in (11, 22, 33),
    }


def personal_year(birth_date: date, year: int) -> Dict[str, Any]:
    """Ano Pessoal: dia + mês de nascimento + ano corrente (vira em 1º de janeiro)."""
    total = (
        _reduce(birth_date.day, master_numbers=False)
        + _reduce(birth_date.month, master_numbers=False)
        + _reduce(year, master_numbers=False)
    )
    return _cycle(total)


def personal_month(birth_date: date, year: int, month: int) -> Dict[str, Any]:
    """Mês Pessoal: Ano Pessoal (reduzido) + mês do calendário."""
    year_cycle = personal_year(birth_date, year)
    return _cycle(year_cycle["reduced"] + _reduce(month, master_numbers=False))


def personal_day(birth_date: date, target: date) -> Dict[str, Any]:
    """Dia Pessoal: Mês Pessoal (reduzido) + dia do calendário."""
    month_cycle = personal_month(birth_date, target.year, target.month)
    return _cycle(month_cycle["reduced"] + _reduce(target.day, master_numbers=False))


def universal_day(target: date) -> Dict[str, Any]:
    """Dia Universal: soma dos dígitos de dia, mês e ano da data."""
    total = (
        _reduce(target.day, master_numbers=False)
        + _reduce(target.month, master_numbers=False)
        + _reduce(target.year, master_numbers=False)
    )
    return _cycle(total)


def daily_cycles(birth_date: date, target: date) -> Dict[str, Any]:
    """Todos os ciclos de um dia, no formato usado pela leitura diária."""
    return {
        "date": target.isoformat(),
        "year": personal_year(birth_date, target.year),
        "month": personal_month(birth_date, target.year, target.month),
        "day": personal_day(birth_date, target),
        "universal_day": universal_day(target),
    }
