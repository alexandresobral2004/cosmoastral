"""
Observador (latitude, longitude e instante em UTC) usado pelos cálculos astrológicos.

Mantém a interface que o código já usava (`lat`/`lon` em texto = graus ou número = radianos, `date` em
texto 'AAAA/MM/DD HH:MM:SS' ou datetime), mas sem depender do PyEphem: as posições vêm da Swiss Ephemeris.
"""
import math
from datetime import datetime


class UTCDate(datetime):
    """datetime que também responde a .datetime(), como a data do PyEphem."""

    def datetime(self) -> datetime:  # type: ignore[override]
        return datetime(self.year, self.month, self.day, self.hour, self.minute, self.second, self.microsecond)


def _to_utc_date(value) -> UTCDate:
    if isinstance(value, str):
        value = datetime.strptime(value.strip(), "%Y/%m/%d %H:%M:%S")
    if not isinstance(value, datetime):
        raise TypeError(f"Data inválida para o observador: {value!r}")
    return UTCDate(value.year, value.month, value.day, value.hour, value.minute, value.second, value.microsecond)


class Observer:
    def __init__(self) -> None:
        self._lat = 0.0  # radianos
        self._lon = 0.0
        self._date = _to_utc_date(datetime(2000, 1, 1, 12, 0, 0))

    # texto = graus; número = radianos (igual ao PyEphem)
    @staticmethod
    def _angle(value) -> float:
        return math.radians(float(value)) if isinstance(value, str) else float(value)

    @property
    def lat(self) -> float:
        return self._lat

    @lat.setter
    def lat(self, value) -> None:
        self._lat = self._angle(value)

    @property
    def lon(self) -> float:
        return self._lon

    @lon.setter
    def lon(self, value) -> None:
        self._lon = self._angle(value)

    @property
    def date(self) -> UTCDate:
        return self._date

    @date.setter
    def date(self, value) -> None:
        self._date = _to_utc_date(value)

    @property
    def lat_deg(self) -> float:
        return math.degrees(self._lat)

    @property
    def lon_deg(self) -> float:
        return math.degrees(self._lon)
