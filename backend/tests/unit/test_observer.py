from datetime import datetime
from math import radians

import pytest

from app.services.observer import Observer


def test_texto_e_graus_numero_e_radianos_como_no_pyephem():
    o = Observer()
    o.lat = "-23.5505"
    o.lon = "-46.6333"
    assert o.lat == pytest.approx(radians(-23.5505))
    assert o.lat_deg == pytest.approx(-23.5505) and o.lon_deg == pytest.approx(-46.6333)
    copia = Observer()
    copia.lat = o.lat  # número = radianos: a cópia mantém o mesmo ângulo
    assert copia.lat_deg == pytest.approx(-23.5505)


def test_data_aceita_texto_e_datetime_e_responde_datetime():
    o = Observer()
    o.date = "2026/10/16 15:30:00"
    assert o.date.datetime() == datetime(2026, 10, 16, 15, 30, 0)
    o.date = datetime(1990, 8, 15, 17, 30)
    assert o.date.datetime() == datetime(1990, 8, 15, 17, 30)
    assert o.date.strftime("%Y/%m/%d") == "1990/08/15"


def test_data_invalida_falha():
    o = Observer()
    with pytest.raises(ValueError):
        o.date = "16/10/2026"
    with pytest.raises(TypeError):
        o.date = 12345
