---
title: "Tailwind v4 entra sem preflight e sem camada, para não resetar o site nem perder para o CSS antigo"
author: Francisco
date: 2026-12-06
branch: tailwind-fase-1
cost: { minutes: 33, tokens: 276633 }
id: l-df98abe6
scope: repo
status: active
src: agent
touches:
  - app/layout.tsx
  - src/components/landing-page.tsx
  - src/styles/tailwind.css
  - postcss.config.mjs
  - app/prototipo-tailwind/prototipo.css
  - app/prototipo-tailwind/page.tsx
  - package.json
  - package-lock.json
  - "__tests__/components/landing-page.test.tsx"
---

## Decided
Migrar o site para Tailwind v4 em fases. Na fase 1 (base e landing), o CSS de utilitários entra sem preflight e sem @layer, para o reset e o CSS antigo não mudarem as páginas que ainda não foram migradas. As cores ficam fixas nos tokens do tema escuro e claro.

In the code: src/styles/tailwind.css, app/layout.tsx, src/components/landing-page.tsx (commit ed165bc, branch tailwind-fase-1).

## Tried and ruled out
- `@import "tailwindcss/utilities" prefix(tw)` não aplica o prefixo nesta versão (4.3.5): as classes saem sem prefixo. Por isso as classes ficam sem prefixo.
- Utilitários dentro de @layer perdem para as regras globais de elemento (h1, h2, ol) do CSS antigo: títulos saem escuros e pequenos. Ficam fora de camada.
- Sem `@import "tailwindcss/theme"`, faltam espaçamento, breakpoints e blur: size-96, md: e px-6 não são gerados.
- `!pl-12` (prefixo de important) continua gerado pelo v4; não é erro.
- `timeout` não existe no macOS: scripts de revisão que dependem dele falham com exit 127.

## Watch out
- scripts/pedir-revisao.sh compara a árvore de trabalho inteira com a main, não só o commit: com alterações não commitadas de outras pessoas, a revisão pega o diff do repositório todo. Rodar a revisão numa worktree limpa.
- Antes de mergear, commitar package.json, package-lock.json e postcss.config.mjs; sem eles o build quebra num checkout limpo.
- Três testes de __tests__/components/landing-page.test.tsx dependem de classes landing-ceu, landing-sistema e landing-blog-cta, que a migração removeu.
- O título do hero da landing atual sai branco sobre fundo creme, com e sem Tailwind: problema antigo, não causado pela migração.
