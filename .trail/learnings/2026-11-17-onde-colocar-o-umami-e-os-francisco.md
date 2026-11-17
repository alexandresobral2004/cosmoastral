---
title: Onde colocar o Umami e os eventos de lead
author: Francisco
date: 2026-11-17
branch: main
cost: { minutes: 1, tokens: 46571 }
touches:
  - "__tests__/components/personal-day-calculator.test.tsx"
  - "__tests__/services/numerology-cycles.test.ts"
  - app/numerologia/numero-do-dia/page.tsx
  - backend/app/api/interpretation/numerology.py
  - backend/app/services/astrology_calculator.py
  - backend/app/services/best_timing_calculator.py
  - backend/app/services/daily_info_calculator.py
  - backend/app/services/daily_scoring.py
  - backend/app/services/numerology_calculator.py
  - backend/app/services/numerology_cycles.py
---

## Decided
- Umami entra no app/layout.tsx (RootLayout), uma vez, com next/script afterInteractive e env vars (NEXT_PUBLIC_UMAMI_SRC, NEXT_PUBLIC_UMAMI_WEBSITE_ID), no mesmo padrão do GA opcional (NEXT_PUBLIC_GA_ID) que já existe no mesmo arquivo.
- Usar data-domains com o domínio de produção para não contar localhost e previews.
- Leads medidos por eventos: mini_mapa_enviado (mini-map-form.tsx, ao chegar em status done), cadastro_concluido e login (auth-portal.tsx), cta_entrar (landing-page.tsx, onEnter).
- Propriedades de evento nunca levam e-mail, nome, data, hora ou cidade de nascimento.

## Tried and ruled out
- Colocar o script em dashboard/layout.tsx ou login/layout.tsx: são layouts parciais e deixariam rotas sem medição.
- Colar o snippet cru com defer no JSX: o projeto usa next/script para terceiros.
- Tratar envio do mini mapa como lead: o form pede confirmação por e-mail ("Falta um passo"), então envio não é lead confirmado.

## Watch out
- Não há rota de confirmação de e-mail identificada no front. Medir confirmação exige evento na página que o link abre, ou evento server-side pela API do Umami (decisão pendente).
- Confirmar se NEXT_PUBLIC_GA_ID está setado em produção antes de decidir se o Umami substitui ou complementa o GA. Não verificado.
- Há um beacon do Cloudflare na cadeia crítica (aprendizado de 19/10 sobre PageSpeed); mais um script de terceiros precisa de afterInteractive.
- Umami sem cookies tende a dispensar banner para métricas agregadas. Citar o Umami na política de privacidade (não verificado).
