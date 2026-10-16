---
title: "PyEphem removido: Swiss Ephemeris é o único motor"
author: Francisco
date: 2026-10-16
branch: main
cost: { minutes: 6, tokens: 51500 }
touches:
  - backend/app/services/astrology_calculator.py
  - backend/app/services/best_timing_calculator.py
  - backend/app/services/daily_info_calculator.py
  - backend/app/services/ephemeris.py
  - backend/app/services/moon_calendar.py
  - backend/app/services/moon_void_calculator.py
  - backend/app/services/transits_calculator.py
  - backend/requirements-minimal.txt
  - backend/requirements-prod-fixed.txt
  - backend/requirements-prod.txt
---

## Decided
- PyEphem saiu do app e dos requirements. Posições, retrogradação, Quíron, nodos médios, Ascendente/Meio do Céu e fases da Lua vêm da Swiss Ephemeris (backend/app/services/ephemeris.py). Observer próprio em services/observer.py (lat/lon em texto = graus, número = radianos; date em texto ou datetime).
- Auditoria dos 19 mapas salvos no banco local: nenhum signo muda (Sol, Lua, Ascendente); o mapa natal já vinha da Swiss.
## Tried and ruled out
- Quíron kepleriano simplificado do código antigo: dava ~249° contra 28,8° da Swiss em 16/10/2026 (erro de ~220°).
## Watch out
- Casas do calculate_birth_chart seguem iguais (a partir do Ascendente); só Ascendente e Meio do Céu passaram à Swiss. O cache de mapa (chart_data_cache) é em memória e zera ao reiniciar.
- Supera o aprendizado «Efemérides: tudo pela Swiss Ephemeris (módulo único)», que ainda listava o PyEphem para fases e Ascendente.
