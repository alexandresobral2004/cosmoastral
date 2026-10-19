---
title: Avaliação das recomendações do PageSpeed (desempenho do front)
author: Francisco
date: 2026-10-19
branch: main
cost: { minutes: 1, tokens: 36160 }
touches:
  - backend/.coverage
  - src/styles/main.css
  - next.config.mjs
  - package.json
  - public/numerologia/hero.jpg
  - src/lib/blog.ts
---

## Decided
- Ordem sugerida: (1) trocar o @import do Google Fonts (src/styles/main.css:12 e theme.css:21, duplicado) por next/font; (2) converter imagens para WebP/AVIF, usar next/image com priority no hero e cache longo para /numerologia e /icons via headers() no next.config.mjs; (3) browserslist moderno no package.json.
- Itens do Google "bloqueio de renderização" e "árvore de dependência" são a mesma causa: a cadeia HTML → CSS → CSS do Google Fonts → fonte.
- Nada foi aplicado ainda: só a avaliação, aguardando o usuário confirmar.

## Tried and ruled out
- Não há pasta frontend/: o Next fica na raiz do repositório (app/, src/, next.config.mjs).

## Watch out
- LCP: public/numerologia/hero.jpg (295 KB) entra como background CSS (numerology-report.css:29 e :176), então o navegador o descobre tarde; background não passa por next/image.
- Só /sw.js tem Cache-Control definido; arquivos de public/ saem com max-age=0. Ao ativar cache longo, trocar o nome do arquivo quando a imagem mudar.
- Capas do blog usam <img> com URL da API (imageSrc em src/lib/blog.ts), sem next/image nem width/height.
- Trocar a fonte pode alterar o visual (Tinos e Inter): comparar antes e depois no navegador.
