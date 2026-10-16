from datetime import datetime

import pytest

pytest.importorskip("swisseph")

from app.services import ephemeris as eph  # noqa: E402


def test_sol_em_j2000_bate_com_o_valor_publicado():
    # Longitude geocêntrica do Sol em 2000-01-01 12:00 UT: 280,37° (10° de Capricórnio)
    assert eph.longitude("sun", datetime(2000, 1, 1, 12)) == pytest.approx(280.37, abs=0.02)


def test_sol_no_equinocio_de_marco_de_2026_esta_em_zero_de_aries():
    # equinócio: 20/03/2026 14:46 UTC. Antes do referencial da data estar certo, isso saía 0,37° errado
    assert abs((eph.longitude("sun", datetime(2026, 3, 20, 14, 46)) + 180) % 360 - 180) < 0.01


def test_sol_no_solsticio_de_dezembro_de_2026_entra_em_capricornio():
    # solstício: 21/12/2026 ~20:50 UTC
    assert eph.longitude("sun", datetime(2026, 12, 21, 21, 0)) == pytest.approx(270.0, abs=0.05)


def test_retrogradacao_pela_velocidade_em_periodos_conhecidos():
    assert eph.is_retrograde("mercury", datetime(2025, 7, 30, 12))
    assert eph.is_retrograde("mercury", datetime(2025, 11, 20, 12))
    assert not eph.is_retrograde("mercury", datetime(2025, 9, 20, 12))
    assert eph.speed("sun", datetime(2026, 1, 1)) > 0 and eph.speed("moon", datetime(2026, 1, 1)) > 10


def test_corpo_desconhecido_falha():
    with pytest.raises(ValueError):
        eph.longitude("vulcano", datetime(2026, 1, 1))


def test_quiron_nodos_e_ascendente_pela_swiss():
    # Quíron em 16/10/2026: ~28,8° (Áries); o cálculo kepleriano antigo dava ~249° (Sagitário)
    assert eph.longitude("chiron", datetime(2026, 10, 16, 15)) == pytest.approx(28.79, abs=0.05)
    node = eph.longitude("mean_node", datetime(2026, 10, 16, 15))
    assert node == pytest.approx(326.9, abs=0.2)
    cusps, asc, mc = eph.houses(datetime(2026, 10, 16, 15), -3.73, -38.52)
    assert len(cusps) == 12 and 0 <= asc < 360 and 0 <= mc < 360
