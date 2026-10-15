---
title: Roda do mapa natal com dados reais (endpoint /birth-chart/wheel)
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 27, tokens: 97236 }
touches:
  - backend/app/api/auth.py
  - src/components/birth-chart-wheel.tsx
  - src/services/api/auth-api.ts
  - src/services/api/types.ts
  - "__tests__/components/birth-chart-wheel.test.tsx"
  - "__tests__/services/chart-wheel-geometry.test.ts"
  - backend/app/services/chart_wheel.py
  - backend/tests/unit/test_chart_wheel.py
  - src/utils/chart-wheel-geometry.ts
  - backend/app/core/config.py
---

## Decided
- Roda = componente SVG próprio (src/components/birth-chart-wheel.tsx) alimentado por GET /api/auth/birth-chart/wheel (backend/app/services/chart_wheel.py): longitudes, 12 cúspides Placidus, ASC, MC e aspectos maiores.
- Geometria pura em src/utils/chart-wheel-geometry.ts: ASC fixo à esquerda (180°), longitude cresce anti-horário; spreadAngles afasta glifos próximos.
- Cúspides no kerykeion v5: kr.first_house..twelfth_house (.abs_pos). `kr.houses` NÃO existe (código antigo em swiss_ephemeris_calculator.py que o usa cai silenciosamente no fallback).

## Tried and ruled out
- Opções A (ChartDrawer do kerykeion) e B (AstroChart npm): não escolhidas; mantido o visual do app.
- Testes em __tests__/utils são ignorados pelo jest; usar __tests__/services.

## Watch out
- Porta 3000 ocupada na máquina: subir com FRONTEND_PORT=3001.
- A roda ainda não foi conferida visualmente no navegador.
