---
title: "SEO técnico e peso do dashboard: imagem OG, noindex, sitemap e seções sob demanda"
author: Francisco
date: 2026-10-21
branch: main
cost: { minutes: 9, tokens: 90403 }
touches:
  - "__tests__/components/auth/auth-portal.test.tsx"
  - "__tests__/components/dashboard/cosmos-dashboard.test.tsx"
  - "__tests__/hooks/useAuth.test.tsx"
  - "__tests__/services/api-auth.test.ts"
  - "app/blog/[slug]/page.tsx"
  - "app/blog/horoscopo/[periodo]/[signo]/page.tsx"
  - "app/blog/horoscopo/[periodo]/page.tsx"
  - app/blog/mapa-astral-gratis/page.tsx
  - app/blog/numerologia-gratis/page.tsx
  - app/blog/page.tsx
---

## Decided
- Auditoria das 207 URLs do sitemap em produção (21/10): títulos e descrições sem duplicatas, canonical e h1 corretos; os problemas eram outros.
- og:image faltava em 205 páginas: o Next NÃO herda a imagem do layout (nem de app/opengraph-image.tsx) quando a página define o próprio `openGraph`. Solução: app/opengraph-image.tsx gera a imagem e src/lib/seo.ts exporta DEFAULT_OG_IMAGES, incluída em cada openGraph sem imagem própria (artigos do blog mantêm a capa).
- Layout raiz sem canonical (era herdado pela home), favicon em /icons (vite.svg dava 404), JSON-LD com @graph Organization + WebSite + WebApplication.
- noindex em /onboarding (layout novo) e /interpretation/*; robots.txt só bloqueia /api/ para o Google conseguir ler o noindex.
- Sitemap: saiu /interpretation (404); entraram /blog/mapa-astral-gratis e /blog/numerologia-gratis; conteúdo fixo sem lastModified; /blog usa a data do artigo mais recente.
- Dashboard 347 kB -> 138 kB: seções e admin em src/components/dashboard-sections/lazy.tsx (next/dynamic, ssr:false). O teste do dashboard simula esse módulo.
## Tried and ruled out
- Herdar a imagem pelo arquivo opengraph-image sozinho: só vale para páginas sem openGraph (conferido no HTML do build).
## Watch out
- Ao criar página nova com openGraph, incluir `images: DEFAULT_OG_IMAGES`.
- ImageResponse não tem fonte para "★": usar SVG.
- Auditar com o script de varredura do sitemap (status, title, description, canonical, h1, og:image) depois de cada deploy.
