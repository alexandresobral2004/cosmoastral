---
title: "Partes da história: propósito, sem remissões e regras de regeneração"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 17, tokens: 105361 }
touches:
  - backend/app/services/jev_service.py
  - backend/app/services/numerology_ai.py
  - backend/tests/unit/test_numerology_ai.py
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/api/interpretation/numerology.py
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology/report-blocks.tsx
  - src/components/numerology/report-section.tsx
  - src/components/numerology/story.tsx
---

## Decided
- Cada seção do relatório tem `proposito` (frase fixa, do sistema) e cada parte da história tem `Part.proposito`; a tela mostra "O que esta parte mostra". O propósito não entra no prompt nem no hash.
- As remissões "Já apresentado/veja «X»" foram retiradas do relatório: cada texto fica só no primeiro lugar em que aparece e item que sobraria vazio some. No nome, número-chave e sobrenome vivem dentro de «Nome 1» e do último nome; o trânsito de letras foi para «Seus nomes ao longo da vida».
- O fecho da história não reconta fases: só o que liga retrato, passado, presente e futuro.
- Cada parte recebe como "já escrito" SÓ as partes anteriores. Com as posteriores (velhas) a IA imitava o estilo delas, sem marcadores [F#], e a parte era rejeitada.
- write_part tenta até 3 vezes; Jev só descarta com confiança >= 0,7.

## Tried and ruled out
- Remissão curta repetida ("veja «Motivação»") em vários itens: continuava sendo repetição e o teste de textos repetidos a pegou.

## Watch out
- O hash inclui RULES, tarefa, fontes e dados: qualquer ajuste de prompt ou do relatório marca as histórias salvas de TODOS os usuários como desatualizadas (regeneração custa OpenAI + Jev). Juntar os ajustes num lote só antes de cada deploy.
- O Jev corta parágrafos com erro real (ex.: ano pessoal fora do lugar), mas se a IA escrever só 2 parágrafos uma reprovação derruba a parte; por isso pedimos 3 a 4.
