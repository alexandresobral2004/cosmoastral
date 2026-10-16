import type { BirthChartWheelData } from '@/services/api/types';

/** Mapa de referência (08/09/2017 11:48, Sobral-CE), calculado pelo backend e conferido com o Astro.com. */
export const referenceChart: BirthChartWheelData = {
  "house_system": "Placidus",
  "ascendant": 261.811,
  "midheaven": 168.5855,
  "houses": [
    261.811,
    288.9384,
    317.4034,
    348.5855,
    21.3018,
    52.7281,
    81.811,
    108.9384,
    137.4034,
    168.5855,
    201.3018,
    232.7281
  ],
  "planets": [
    {
      "key": "sun",
      "name": "Sol",
      "longitude": 166.1386,
      "sign": "Virgem",
      "degree": 16.14,
      "house": 9,
      "retrograde": false
    },
    {
      "key": "moon",
      "name": "Lua",
      "longitude": 15.2208,
      "sign": "Áries",
      "degree": 15.22,
      "house": 4,
      "retrograde": false
    },
    {
      "key": "mercury",
      "name": "Mercúrio",
      "longitude": 149.1465,
      "sign": "Leão",
      "degree": 29.15,
      "house": 9,
      "retrograde": false
    },
    {
      "key": "venus",
      "name": "Vênus",
      "longitude": 136.1126,
      "sign": "Leão",
      "degree": 16.11,
      "house": 8,
      "retrograde": false
    },
    {
      "key": "mars",
      "name": "Marte",
      "longitude": 152.0435,
      "sign": "Virgem",
      "degree": 2.04,
      "house": 9,
      "retrograde": false
    },
    {
      "key": "jupiter",
      "name": "Júpiter",
      "longitude": 203.4332,
      "sign": "Libra",
      "degree": 23.43,
      "house": 11,
      "retrograde": false
    },
    {
      "key": "saturn",
      "name": "Saturno",
      "longitude": 261.344,
      "sign": "Sagitário",
      "degree": 21.34,
      "house": 12,
      "retrograde": false
    },
    {
      "key": "uranus",
      "name": "Urano",
      "longitude": 28.0093,
      "sign": "Áries",
      "degree": 28.01,
      "house": 5,
      "retrograde": true
    },
    {
      "key": "neptune",
      "name": "Netuno",
      "longitude": 342.7581,
      "sign": "Peixes",
      "degree": 12.76,
      "house": 3,
      "retrograde": true
    },
    {
      "key": "pluto",
      "name": "Plutão",
      "longitude": 286.9538,
      "sign": "Capricórnio",
      "degree": 16.95,
      "house": 1,
      "retrograde": true
    },
    {
      "key": "true_node",
      "name": "Nodo Norte",
      "longitude": 144.1195,
      "sign": "Leão",
      "degree": 24.12,
      "house": 9,
      "retrograde": true
    },
    {
      "key": "chiron",
      "name": "Quíron",
      "longitude": 357.0416,
      "sign": "Peixes",
      "degree": 27.04,
      "house": 4,
      "retrograde": true
    }
  ],
  "aspects": [
    {
      "planet1": "sun",
      "planet2": "saturn",
      "type": "square",
      "orb": 5.21,
      "applying": true
    },
    {
      "planet1": "sun",
      "planet2": "neptune",
      "type": "opposition",
      "orb": 3.38,
      "applying": false
    },
    {
      "planet1": "sun",
      "planet2": "pluto",
      "type": "trine",
      "orb": 0.82,
      "applying": true
    },
    {
      "planet1": "sun",
      "planet2": "ascendant",
      "type": "square",
      "orb": 5.67,
      "applying": true
    },
    {
      "planet1": "sun",
      "planet2": "midheaven",
      "type": "conjunction",
      "orb": 2.45,
      "applying": true
    },
    {
      "planet1": "moon",
      "planet2": "venus",
      "type": "trine",
      "orb": 0.89,
      "applying": true
    },
    {
      "planet1": "moon",
      "planet2": "pluto",
      "type": "square",
      "orb": 1.73,
      "applying": true
    },
    {
      "planet1": "mercury",
      "planet2": "mars",
      "type": "conjunction",
      "orb": 2.9,
      "applying": false
    },
    {
      "planet1": "mercury",
      "planet2": "uranus",
      "type": "trine",
      "orb": 1.14,
      "applying": false
    },
    {
      "planet1": "mercury",
      "planet2": "true_node",
      "type": "conjunction",
      "orb": 5.03,
      "applying": false
    },
    {
      "planet1": "venus",
      "planet2": "saturn",
      "type": "trine",
      "orb": 5.23,
      "applying": true
    },
    {
      "planet1": "venus",
      "planet2": "ascendant",
      "type": "trine",
      "orb": 5.7,
      "applying": true
    },
    {
      "planet1": "mars",
      "planet2": "uranus",
      "type": "trine",
      "orb": 4.03,
      "applying": false
    },
    {
      "planet1": "mars",
      "planet2": "true_node",
      "type": "conjunction",
      "orb": 7.92,
      "applying": false
    },
    {
      "planet1": "jupiter",
      "planet2": "saturn",
      "type": "sextile",
      "orb": 2.09,
      "applying": false
    },
    {
      "planet1": "jupiter",
      "planet2": "uranus",
      "type": "opposition",
      "orb": 4.58,
      "applying": true
    },
    {
      "planet1": "jupiter",
      "planet2": "true_node",
      "type": "sextile",
      "orb": 0.69,
      "applying": true
    },
    {
      "planet1": "jupiter",
      "planet2": "ascendant",
      "type": "sextile",
      "orb": 1.62,
      "applying": false
    },
    {
      "planet1": "saturn",
      "planet2": "true_node",
      "type": "trine",
      "orb": 2.78,
      "applying": true
    },
    {
      "planet1": "saturn",
      "planet2": "chiron",
      "type": "square",
      "orb": 5.7,
      "applying": true
    },
    {
      "planet1": "saturn",
      "planet2": "ascendant",
      "type": "conjunction",
      "orb": 0.47,
      "applying": true
    },
    {
      "planet1": "saturn",
      "planet2": "midheaven",
      "type": "square",
      "orb": 2.76,
      "applying": false
    },
    {
      "planet1": "uranus",
      "planet2": "true_node",
      "type": "trine",
      "orb": 3.89,
      "applying": false
    },
    {
      "planet1": "neptune",
      "planet2": "midheaven",
      "type": "opposition",
      "orb": 5.83,
      "applying": false
    },
    {
      "planet1": "pluto",
      "planet2": "midheaven",
      "type": "trine",
      "orb": 1.63,
      "applying": false
    },
    {
      "planet1": "true_node",
      "planet2": "ascendant",
      "type": "trine",
      "orb": 2.31,
      "applying": true
    },
    {
      "planet1": "chiron",
      "planet2": "ascendant",
      "type": "square",
      "orb": 5.23,
      "applying": true
    }
  ],
  "meta": {
    "local_time": "11:48",
    "utc_time": "14:48",
    "sidereal_time": "11:18:01",
    "latitude": "3s41'10",
    "longitude": "40w20'59",
    "timezone": "America/Fortaleza",
    "sun_sign": "Virgem",
    "ascendant_sign": "Sagitário"
  }
} as BirthChartWheelData;
