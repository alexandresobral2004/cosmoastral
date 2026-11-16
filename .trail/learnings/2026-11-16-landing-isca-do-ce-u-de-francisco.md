---
title: "Landing: isca do céu de hoje e nome CosmoAstral"
author: Francisco
date: 2026-11-16
branch: main
cost: { minutes: 7, tokens: 72244 }
touches:
  - "__tests__/components/landing-page.test.tsx"
  - app/ceu-de-hoje/page.tsx
  - app/landing-client.tsx
  - app/page.tsx
  - src/components/dashboard-sections/subscription-section.tsx
  - src/components/landing-page.tsx
  - src/styles/landing-page.css
  - "__tests__/lib/sky-today.test.ts"
  - src/lib/sky-today.ts
---

## Decided
- Direção 3 da landing: seção "Céu de hoje" com o céu do dia, sem login, que leva a "Ver meu mapa" e a /ceu-de-hoje. Fica em src/components/landing-page.tsx e some quando a API não responde.
- O dado do céu é buscado no servidor em app/page.tsx (getSky em src/lib/sky-today.ts) e passado a LandingPageClient. A função de texto é montarIscaCeu, pura e testada em __tests__/lib/sky-today.test.ts.
- getSky saiu de app/ceu-de-hoje/page.tsx, que agora importa de src/lib/sky-today.ts. Uma regra, um lugar.
- Nome do sistema: CosmoAstral, igual ao domínio cosmoastral.com.br. Ajustado no painel de assinatura (src/components/dashboard-sections/subscription-section.tsx).

## Tried and ruled out
- Renderizar a página inicial direto nos testes: app/page.tsx virou async (busca o céu no servidor), e o teste falhava com "Objects are not valid as a React child". O teste agora monta LandingPageClient com sky={null}.

## Watch out
- Não há `timeout` no macOS. Um comando com `timeout` falha calado se o grep filtra a saída; confira o exit code ou rode sem ele.
- A isca não foi verificada no navegador. A suíte passa (913 testes) e o tsc não aponta erro, mas o visual precisa de conferência.
- Nada foi commitado.
