---
title: Página inicial da numerologia e remoção da interpretação antiga por RAG
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 11, tokens: 295702 }
touches:
  - "__tests__/components/numerology-landing.test.tsx"
  - src/components/numerology-section.tsx
  - src/components/numerology/landing.tsx
  - src/styles/numerology-report.css
  - src/services/api/numerology-api.ts
  - backend/app/services/jev_service.py
  - backend/app/services/numerology_ai.py
  - backend/tests/unit/test_numerology_ai.py
---

## Decided
- A tela antiga "Interpretação Numerológica Completa" (POST /numerology/interpretation, RAG sem validação de fonte) saiu da tela e do cliente de API; o endpoint segue no backend, sem uso. O relatório detalhado é o único caminho de interpretação.
- Antes de gerar o mapa, a numerologia mostra NumerologyLanding (numerology/landing.tsx): hero escuro com hero.jpg, título serif, botão `nr-btn-primary nr-btn-lg` e 3 cartões com as imagens n9/n5/n7. Depois do mapa gerado, volta o cabeçalho de sempre.
- Bug achado na captura do usuário: o título do teaser do relatório ficava escuro sobre fundo escuro; `.nr-teaser-title` ganhou `color: #fff`.

## Tried and ruled out
- renderToStaticMarkup no jest (falta TextEncoder): para uma captura estática usar `render` do Testing Library e gravar `container.innerHTML`.

## Watch out
- A captura estática usa o tema padrão (botão roxo, cartões escuros); no app o tema é laranja/claro. Não é bug.
