from app.services.chart_wheel import find_aspects, house_of

EQUAL_CUSPS = [i * 30.0 for i in range(12)]


def test_house_of_equal_houses():
    assert house_of(0.0, EQUAL_CUSPS) == 1
    assert house_of(29.9, EQUAL_CUSPS) == 1
    assert house_of(30.0, EQUAL_CUSPS) == 2
    assert house_of(359.0, EQUAL_CUSPS) == 12


def test_house_of_wraps_around_zero():
    cusps = [(340.0 + i * 30.0) % 360 for i in range(12)]
    assert house_of(350.0, cusps) == 1
    assert house_of(5.0, cusps) == 1
    assert house_of(10.0, cusps) == 2


def test_find_aspects_detects_main_aspects():
    longitudes = {"sun": 0.0, "moon": 120.0, "mars": 180.0, "venus": 92.0}
    found = {(a["planet1"], a["planet2"]): a["type"] for a in find_aspects(longitudes)}
    assert found[("sun", "moon")] == "trine"
    assert found[("sun", "mars")] == "opposition"
    assert found[("sun", "venus")] == "square"


def test_find_aspects_respects_orb_and_wraparound():
    assert find_aspects({"a": 0.0, "b": 40.0}) == []
    near = find_aspects({"a": 359.0, "b": 3.0})
    assert near[0]["type"] == "conjunction" and near[0]["orb"] == 4.0
