---
title: "Umami e eventos de lead implementados: helper track e armadilha do teste de auth"
author: Francisco
date: 2026-11-17
branch: main
cost: { minutes: 17, tokens: 43113 }
touches:
  - ".env.example"
  - "__tests__/components/auth/auth-portal.test.tsx"
  - "__tests__/components/mini-map-form.test.tsx"
  - "__tests__/components/personal-day-calculator.test.tsx"
  - "__tests__/services/numerology-cycles.test.ts"
  - app/layout.tsx
  - app/numerologia/numero-do-dia/page.tsx
  - backend/app/api/interpretation/numerology.py
  - backend/app/services/astrology_calculator.py
  - backend/app/services/best_timing_calculator.py
---

## Decided
- Helper único em src/lib/analytics.ts (track), que nunca lança. Eventos: mini_mapa_enviado (mini-map-form), cta_entrar {local: cabecalho|hero} (landing-page), cadastro_criado e login (auth-portal). Nomes de propriedade sem dados pessoais.
- Umami no app/layout.tsx com next/script, só quando NEXT_PUBLIC_UMAMI_SRC e NEXT_PUBLIC_UMAMI_WEBSITE_ID existem, e data-domains com o domínio de produção. Variáveis documentadas no .env.example.
- Jev ativado e testado com uma chamada Noul (resposta 0.98), usando SDK typesafe-sdk numa venv isolada, com a chave do .env.

## Tried and ruled out
- Chamar track dentro do próprio teste sem esperar o fluxo terminar: onAuthSuccess vazava para o teste seguinte (clearAllMocks só roda no beforeEach). Solução: esperar onAuthSuccess dentro do mesmo teste.
- Buscar o SDK do Jev com find no sistema inteiro: travou 120s. Use a venv do projeto ou um caminho conhecido.

## Watch out
- NEXT_PUBLIC_* são fixadas no build do Next: definir as variáveis em produção exige novo deploy.
- O layout não tem teste unitário; a verificação foi tsc (0 erros) e a suíte completa (922 testes). Não foi checado no navegador.
- O evento de cadastro é cadastro_criado, não cadastro_concluido: a conta é criada antes da verificação de e-mail, então não é lead confirmado.
