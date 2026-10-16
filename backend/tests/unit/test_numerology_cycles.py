from datetime import date

from app.services import numerology_cycles as nc
from app.services.numerology_calculator import NumerologyCalculator


def test_ano_pessoal_exemplo_15_08_em_2026():
    # 1+5 = 6, 0+8 = 8, 2+0+2+6 = 10 -> 1; 6+8+1 = 15 -> 6
    assert nc.personal_year(date(1990, 8, 15), 2026)["number"] == 6


def test_ano_pessoal_igual_ao_calculador_existente():
    for d in (date(1990, 8, 15), date(1985, 1, 1), date(2000, 12, 31)):
        antigo = NumerologyCalculator.calculate_personal_year(d, 2026)["number"]
        assert nc.personal_year(d, 2026)["number"] == antigo


def test_mes_pessoal_encadeia_ano_pessoal():
    # ano pessoal 6 + outubro (1+0 = 1) = 7
    assert nc.personal_month(date(1990, 8, 15), 2026, 10)["number"] == 7


def test_dia_pessoal_encadeia_mes_pessoal():
    # mês pessoal 7 + dia 16 (1+6 = 7) = 14 -> 5
    assert nc.personal_day(date(1990, 8, 15), date(2026, 10, 16))["number"] == 5


def test_dia_universal():
    # 16 -> 7, 10 -> 1, 2026 -> 1: 9
    assert nc.universal_day(date(2026, 10, 16))["number"] == 9


def test_mestre_preservado_e_reduzido_para_encadear():
    # 2+9 = 11 mestre quando o total bruto é 11
    c = nc._cycle(11)
    assert c["number"] == 11 and c["reduced"] == 2 and c["is_master"]
    c = nc._cycle(9)
    assert c["number"] == 9 and not c["is_master"]


def test_dia_pessoal_sempre_de_1_a_9_ou_mestre():
    d = date(1988, 3, 7)
    for i in range(1, 29):
        n = nc.personal_day(d, date(2026, 2, i))
        assert 1 <= n["reduced"] <= 9
        assert n["number"] in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33)


def test_virada_de_ano_muda_ano_pessoal():
    d = date(1990, 8, 15)
    assert nc.personal_year(d, 2026)["number"] != nc.personal_year(d, 2027)["number"]


def test_daily_cycles_formato():
    out = nc.daily_cycles(date(1990, 8, 15), date(2026, 10, 16))
    assert set(out) == {"date", "year", "month", "day", "universal_day"}
    assert out["date"] == "2026-10-16"
