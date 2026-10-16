---
title: "Efemérides: tudo pela Swiss Ephemeris (módulo único)"
author: Francisco
date: 2026-10-16
branch: main
cost: { minutes: 66, tokens: 655297 }
touches:
  - backend/app/services/astrology_calculator.py
  - backend/app/services/fast_transits.py
  - backend/app/services/moon_calendar.py
  - backend/app/services/public_sky.py
  - backend/app/services/retrograde.py
  - backend/app/services/ephemeris.py
  - backend/tests/unit/test_ephemeris.py
  - "__tests__/services/lua-content.test.ts"
  - "app/lua/[slug]/page.tsx"
  - app/lua/fases/page.tsx
---

## Decided
- backend/app/services/ephemeris.py (pyswisseph) é o único ponto de longitude/velocidade/retrogradação. astrology_calculator.calculate_planet_position, public_sky, fast_transits, retrograde e moon_calendar usam ele. O mapa natal já vinha da Swiss via kerykeion.
- Conferido contra a Swiss direta: diferença 0,0000° em 2026 e 1990.
## Tried and ruled out
- PyEphem para longitude: `ephem.Ecliptic(body)` devolve o referencial J2000 (erro uniforme pela precessão: ~0,37° em 2026) e `Body.compute(observer)` dá a Lua topocêntrica (erro de 0,8 a 0,9°). A conversão RA/Dec antiga acertava os planetas mas errava a Lua.
## Watch out
- PyEphem continua só para: fases da Lua (next_new_moon etc.), Observer/hora sideral do ascendente e meio do céu (fallback do mapa natal). Não usar para longitude de astros.
- Teste de referencial: equinócio de 20/03/2026 14:46 UTC deve dar Sol em 0° de Áries (tests/unit/test_ephemeris.py).
