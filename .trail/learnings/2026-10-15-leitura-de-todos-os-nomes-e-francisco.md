---
title: Leitura de todos os nomes e período da vida de cada um
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 7, tokens: 64463 }
touches:
  - backend/app/services/numerology_letters.py
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_letters.py
  - "__tests__/components/numerology-report.test.tsx"
  - backend/scripts/generate_numerology_images.py
  - backend/tests/unit/test_numerology_report.py
  - public/numerologia/hero.jpg
  - public/numerologia/n1.jpg
  - public/numerologia/n11.jpg
  - public/numerologia/n2.jpg
---

## Decided
O relatório (seção "nome") agora traz um item por nome (partículas junto do nome seguinte), com o período da vida que as letras cobrem (cada letra = anos do seu valor, desde o nascimento), situação (vivido/em curso/por vir) e as palavras e orientação do número reduzido do nome. Função nl.name_periods; _name_items em numerology_report.py.
## Tried and ruled out
Mostrar só primeiro nome (número-chave) e último (sobrenome) deixava nomes do meio sem leitura. Não inventei interpretação para letra ou período: as obras não detalham o trânsito de letras.
## Watch out
Primeiro e último nome apontam para "Número-chave"/"Sobrenome" em vez de repetir texto (evita repetição). Os testes do container precisam ser recopiados (tests/ não existe lá).
