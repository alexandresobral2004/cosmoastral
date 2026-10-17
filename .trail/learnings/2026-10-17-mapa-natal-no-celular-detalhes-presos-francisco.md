---
title: "Mapa natal no celular: detalhes presos na caixa da roda e transbordo pelo .cd-sr"
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 20, tokens: 270014 }
touches:
  - "__tests__/components/blog-sidebar.test.tsx"
  - "__tests__/components/dashboard/complete-birth-chart-section.test.tsx"
  - "__tests__/lib/horoscope.test.ts"
  - "app/blog/horoscopo/[periodo]/[signo]/page.tsx"
  - "app/blog/horoscopo/[periodo]/page.tsx"
  - app/blog/page.tsx
  - app/sitemap.ts
  - backend/app/api/horoscope.py
  - backend/app/main.py
  - backend/app/models/database.py
---

## Decided
- ChartDetails (posições, elementos, aspectos) saiu de dentro de BirthChartWheel e é desenhado por <BirthChartDetails> abaixo do resumo, em largura total. BirthChartWheel ganhou `details` (padrão true, testes antigos seguem) e BirthChartDetails busca os dados por conta própria (duas chamadas a /birth-chart/wheel, aceitas).
- .birth-chart-wheel-wrapper deixou de ter 200px de altura fixa: `width: min(100%, 340px)` + aspect-ratio (roda maior no celular; 250/280px nos breakpoints maiores).
- Grade de aspectos ganhou cabeçalho de colunas (sem ele não se sabia a que astro cada coluna se refere) e primeira coluna fixa (sticky) na rolagem.

## Tried and ruled out
- Cache global de promise em birth-chart-wheel.tsx para dividir a chamada: vazou entre testes (a promise pendente do 1º teste era reaproveitada). Removido.
- Janela do Chrome não encolhe para 390px (resize_window ignora); funcionou injetar um iframe de 390px (mesma origem) na página e ler o documento dele.

## Watch out
- Elemento `position: absolute` (.cd-sr) cujo bloco de contenção está fora do `overflow-x:auto` NÃO é cortado e alarga a página (scrollWidth 452 em 390px). Solução: `position: relative` no .cd-scroll.
- full-birth-chart-section.tsx tem o mesmo padrão (roda + detalhes no wrapper) mas não é importado por ninguém; não foi mexido.
- Para testar logado em localhost: cadastro pelo /api/auth/register (EMAIL_VERIFICATION_ENABLED=false local) e `update users set is_premium=true` no Postgres (usuário cosmo, banco cosmoastral). `is_premium` existe no banco e no admin, mas nenhuma rota o exige ainda.
