---
title: Relatório numerológico com design editorial e imagens simbólicas geradas por IA
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 13, tokens: 178739 }
touches:
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology-report.tsx
  - src/services/api/types.ts
  - src/styles/numerology-report.css
  - backend/scripts/generate_numerology_images.py
  - public/numerologia/hero.jpg
  - public/numerologia/n1.jpg
  - public/numerologia/n11.jpg
---

## Decided
- Novo design em componentes pequenos (src/components/numerology/*): capa com 4 medalhões, navegação por seções, linha do tempo de ciclos e realizações com marcador "Você", seções com banner, itens com selo de imagem do número, blocos com tom (pontos fortes, o que observar, como lidar), chips de palavras, cartão da IA e lista "Obras citadas". Entrada em numerology-report.tsx (ReportContent só desenha; NumerologyReportView busca). CSS em src/styles/numerology-report.css sobre os tokens de theme.css (dark violeta + laranja, Tinos/Inter).
- 14 imagens simbólicas (n1-n9, n11, n22, hero, nome, tempo) geradas com gpt-image-1 (medium, ~US$0,05 cada) por backend/scripts/generate_numerology_images.py, otimizadas com sips para JPEG em public/numerologia (1,7 MB). Prompts pedem "sem texto nem numerais": o número é desenhado pelo CSS.
- Sem repetição visual: citação curta (Machado, pp. 39-40) só quando muda dentro do item, obras completas uma vez em "Obras citadas", etiqueta "do sistema" no lugar da legenda longa, e títulos distintos no resumo. Backend devolve `capa.destaques` (4 números com palavras-chave).

## Tried and ruled out
- Chrome headless não renderiza janelas de 390 px de verdade; para ver o celular, forçar `@media all` e largura fixa de 366 px (ou olhar só o layout). Prévia estática: renderToStaticMarkup num teste Jest temporário (TextEncoder polyfill) + Chrome --screenshot, nunca commitado.
- `position: static` no selo (.nr-item-badge) no celular fazia a imagem absoluta esticar pela página; usar `relative`.

## Watch out
- Container do backend não recarrega arquivos copiados: reconstruir (up --build) para ver mudanças em endpoints; /tmp do container é perdido a cada rebuild.
- Reconstruir o backend mata jobs em segundo plano (a geração de imagens roda dentro dele).
- `npm run build` já falhava antes por erros de tsc em outros arquivos; os arquivos de numerologia estão limpos.
