---
title: "Orientação diária: plano, SEO e primeiros passos"
author: Francisco
date: 2026-10-16
branch: main
cost: { minutes: 107, tokens: 396637 }
touches:
  - app/dashboard/layout.tsx
  - "app/interpretation/[topicId]/layout.tsx"
  - app/layout.tsx
  - app/login/layout.tsx
  - app/page.tsx
  - app/sitemap.ts
  - public/robots.txt
  - public/sitemap.xml
  - backend/app/services/numerology_cycles.py
  - backend/tests/unit/test_numerology_cycles.py
---

## Decided
- Plano em docs/PLANO-ORIENTACAO-DIARIA.md (astrologia + numerologia, SEO, design mobile em docs/design/). Cálculo determinístico em código; a IA só redige a partir do JSON do dia.
- Dia pessoal = mês pessoal + dia; mês pessoal = ano pessoal + mês; ano vira em 1º de janeiro. Mestres guardados com o reduzido, encadeando pelo reduzido (backend/app/services/numerology_cycles.py).
- Host canônico do site: https://www.cosmoastral.com.br (raiz redireciona). Sitemap só o dinâmico (app/sitemap.ts); /dashboard e /login com noindex e fora do sitemap.
- Astrolink: sem numerologia; horóscopo personalizado é pago e fica atrás de login (não analisado por dentro).
## Tried and ruled out
- Páginas «horóscopo + signo + data» com texto-modelo: risco de abuso de conteúdo em escala; só páginas com dado real do dia.
## Watch out
- pytest do backend exige plugin de cobertura e dependências do app; rodar os testes puros com `--noconftest -c /dev/null`.
- Fontes de numerologia são fracas e divergem; não copiar texto de sites/livros.
