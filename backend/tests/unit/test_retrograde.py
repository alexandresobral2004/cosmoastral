from datetime import datetime

import pytest

pytest.importorskip("swisseph")

from app.services.retrograde import is_retrograde  # noqa: E402

# Mercúrio retrógrado em 2025: 18/07 a 11/08 e 09/11 a 29/11 (datas astronômicas conhecidas)
def test_mercurio_retrogrado_dentro_dos_periodos_conhecidos():
    assert is_retrograde("mercury", datetime(2025, 7, 30, 12))
    assert is_retrograde("mercury", datetime(2025, 11, 20, 12))


def test_mercurio_direto_fora_dos_periodos():
    assert not is_retrograde("mercury", datetime(2025, 6, 15, 12))
    assert not is_retrograde("mercury", datetime(2025, 9, 20, 12))
    assert not is_retrograde("mercury", datetime(2025, 12, 20, 12))


def test_sol_nunca_e_pedido_e_planeta_desconhecido_falha():
    with pytest.raises(KeyError):
        is_retrograde("sun", datetime(2025, 1, 1))
