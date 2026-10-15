---
title: Interpretação por IA do mapa numerológico presa às fontes do relatório
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 9, tokens: 55404 }
touches:
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/api/interpretation/numerology.py
  - src/components/numerology-report.tsx
  - src/services/api/numerology-api.ts
  - src/services/api/types.ts
  - backend/app/services/numerology_ai.py
  - backend/tests/unit/test_numerology_ai.py
  - backend/app/services/numerology_narrative.py
  - backend/app/services/numerology_report.py
  - backend/docs/numerologia/sintese_conjuncoes_e_repeticoes.json
---

## Decided
- A IA atua como numeróloga pitagórica em POST /api/numerology/report/interpretation (backend/app/services/numerology_ai.py), mas só pode usar os trechos numerados (F1, F2...) que o relatório já cita e deve terminar cada parágrafo com o marcador da fonte.
- validate() descarta parágrafos sem marcador válido ou com termos proibidos (câncer, diagnóstico, etc.), troca [F#] por citação legível ("Machado, pp. 34-35") e interpret() recusa a resposta se sobrar pouco conteúdo. Há cache por usuário e dia, rate limit llm_rate_limit e temperatura 0,3.
- Prompt manda linguagem neutra de gênero (o sistema não sabe o gênero); neutralize() corrige "mantenha-se atenta às" e afins.

## Tried and ruled out
- Confiar só no prompt: a IA colou parágrafos logo abaixo do título e eles passaram sem validação (bloco começava com #). Corrigido separando títulos antes de validar, com teste.

## Watch out
- Testes do backend rodam no container sem pytest (script próprio); o container perde /tmp ao reconstruir.
- A IA ainda pode errar o gênero em casos fora do padrão do neutralize().
