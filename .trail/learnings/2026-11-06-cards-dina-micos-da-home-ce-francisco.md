---
title: "Cards dinâmicos da home: céu do dia e bloco dashboard"
author: Francisco
date: 2026-11-06
branch: feat/cards-dinamicos-home
cost: { minutes: 38, tokens: 234449 }
touches:
  - "__tests__/components/daily-guidance-calendar.test.tsx"
  - "__tests__/components/daily-guidance.test.tsx"
  - "__tests__/components/dashboard/cosmos-dashboard.test.tsx"
  - backend/app/services/daily_guidance_service.py
  - backend/tests/integration/test_daily_guidance_api.py
  - backend/tests/unit/test_daily_guidance_service.py
  - src/components/cosmos-dashboard.tsx
  - src/components/daily-guidance-calendar.tsx
  - src/components/daily-guidance-card.tsx
  - src/components/daily-guidance-week.tsx
---

## Decided
- Insights, áreas e posições planetárias da home vêm do bloco `dashboard` de GET /api/daily-guidance, montado em get_guidance fora do payload e do input_hash.
- A Lua do dia e a retrogradação de Mercúrio são calculadas para o dia alvo: Lua ao meio-dia (get_daily_info com target_date), Mercúrio às 15h UTC (meio-dia de Brasília). Assim alerta, lista e card usam o mesmo instante.
- O front troca de dia pelo fuso de São Paulo (useDayKey), o mesmo critério de today_for() no backend.
- O hero deriva a frase da leitura do dia, sem signo, planeta ou fase fixos.

## Tried and ruled out
- Pôr o bloco no payload: cada variação de grau mudaria o hash e regeneraria o texto da IA.
- Endpoint próprio para o painel: uma requisição a mais e uma segunda fonte para os mesmos temas.

## Watch out
- Antes desta mudança, a Lua e Mercúrio das semanas e do calendário eram os de hoje para todos os dias (datetime.now()).
- trail check acusa conflito por palavra ("dia", "signo do dia", /api/daily-guidance). Não são as regras de horóscopo manual por signo nem de SEO: justificado no commit.
