---
title: "PageSpeed em produção: LCP é a capa do blog, não o hero.jpg"
author: Francisco
date: 2026-10-19
branch: main
cost: { minutes: 5, tokens: 37625 }
touches:
  - "app/blog/[slug]/page.tsx"
  - app/blog/page.tsx
  - app/layout.tsx
  - backend/.coverage
  - backend/app/api/blog.py
  - backend/tests/integration/test_blog_pipeline_api.py
  - src/components/auth-portal.tsx
  - src/components/blog-highlight.tsx
  - src/lib/blog.ts
---

## Decided
- O relatório real do PageSpeed (cosmoastral.com.br) mostrou que o LCP é a primeira capa do blog na home (BlogHighlight), com loading="lazy" e 1200x800 exibida a 662x441, vinda de api.cosmoastral.com.br. Corrigi: primeiro card eager + fetchPriority high, width/height, srcset 480/720/1200.
- Backend: GET /api/public/blog/img/{id}?w= reduz a capa com Pillow (WebP q78) e responde com Cache-Control de 30 dias + immutable (cada capa é uma linha nova em blog_images, o id não se reaproveita). Antes era 1 dia.
- Script do Google Sign-In (/gsi/client, ~99 KiB) saiu do app/layout.tsx e é injetado em auth-portal.tsx, só na tela de login.

## Tried and ruled out
- Minha avaliação inicial (Google Fonts via @import e hero.jpg como gargalo) não aparece no relatório real: o bloqueio são 7 CSS próprios (~32 KiB). Avaliar sempre pelo relatório da URL de produção.
- experimental.optimizeCss (inline do CSS crítico) exige o pacote critters, que não está instalado; não aplicado.

## Watch out
- Pendente: o beacon e o /cdn-cgi/rum do Cloudflare (Web Analytics) estão na cadeia crítica; desligar no painel da Cloudflare, não no código.
- Testes do backend rodam no container (docker compose cp + exec pytest -o addopts=""); no Mac faltam dependências.
