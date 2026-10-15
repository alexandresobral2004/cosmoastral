---
title: "Leitura completa da página: períodos explicados, sem repetições, glossário"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 14, tokens: 62733 }
touches:
  - "__tests__/components/numerology-grade.test.tsx"
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology-report.tsx
  - src/components/numerology/grade.tsx
  - src/components/numerology/life-timeline.tsx
  - src/services/api/types.ts
  - src/styles/numerology-report.css
---

## Decided
- Cada item de ciclo/realização/desafio abre com «Neste período» explicando o que ele é («Realização R1 é um momento de construção e conquista. Vale dos 0 aos 32 anos… com a energia do número 3 (…)»). O significado completo do número aparece uma vez; nos demais itens um aviso curto dentro desse mesmo bloco aponta onde (sem bloco «Já apresentado»).
- As repetições de um ciclo viram um bloco «Números que se repetem neste ciclo»; títulos sem jargão («Seus pontos fortes», «O que observar», «Como lidar com isso», «Palavras-chave do número N»).
- «Letras do seu nome por número» saiu da seção do nome (a grade já mostra as barras). Grade usa os mesmos nomes do relatório («Alma (Motivação)» etc.) e tem ajuda curta sob cada tabela. «Como ler» ganhou o glossário (vibração, siglas C/R/D/DM). Woodward entra em «Obras citadas» via `obras_extras`. A linha do tempo tem frase de propósito.

## Tried and ruled out
- Anexar o aviso de «onde está o significado» ao bloco «Período» do foco: o teste que lê a lista «palavras do ano» quebrou; o aviso só vai no «Neste período».

## Watch out
- Mudar títulos/textos de blocos altera as fontes do prompt (campo contexto) e o hash: as histórias salvas ficam desatualizadas e cada pessoa regenera uma vez.
- Nomes que cobrem idades acima de 100 anos (ex.: Rocha, 103 a 129) continuam listados; não foi simplificado.
