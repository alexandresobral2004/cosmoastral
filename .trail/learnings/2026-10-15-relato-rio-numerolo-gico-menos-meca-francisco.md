---
title: "Relatório numerológico menos mecânico: resumo, repetições, conjunção CD×MO e foco atual"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 32, tokens: 92813 }
touches:
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology-report.tsx
  - src/services/api/types.ts
  - src/styles/numerology-report.css
  - backend/app/services/numerology_narrative.py
  - backend/docs/numerologia/sintese_conjuncoes_e_repeticoes.json
  - src/components/numerology-section.tsx
  - src/styles/numerology-section.css
---

## Decided
- O relatório (backend/app/services/numerology_report.py + numerology_narrative.py) passou a ter ordem narrativa: resumo, personalidade, destino (com conjunção Caminho do Destino × Motivação), passado/presente/futuro, foco agora com próximos anos e perguntas, simbologia e "como ler".
- Texto de ligação é composto por modelos fixos, SEM IA, e marcado como tipo "sistema"/"pergunta" com fonte nula (nunca finge citação). Só os trechos das sínteses carregam obra e página.
- Repetições (obra pp. 63-64): fixos CD, MO, EU, EX e DM mais ciclo, desafio e realizações do período; 2 vezes = duplicidade (lado positivo), 3 ou mais = alerta para não exagerar. A sobreposição de realizações com o período é leitura nossa.
- Conjunção CD × MO: 45 pares sintetizados em backend/docs/numerologia/sintese_conjuncoes_e_repeticoes.json (obra pp. 78-80); 11 vira 2 e 22 vira 4, com prática espiritual.
- Tom: "polaridade negativa" aparece como "O que observar, nas entrelinhas" e a orientação como "Como lidar"; aviso diz que é reflexão e não previsão.

## Tried and ruled out
- Pesquisa na internet trouxe pouco (conteúdo comercial); a melhor referência de como entregar a leitura é o mapa modelo da própria obra (pp. 214-230) e a ética da pág. 5-7.
- Costurar frases com LLM foi descartado por reabrir o risco de invenção.

## Watch out
- O zero (desafio com zero) não tem palavras-chave; keywords() devolve "tratado à parte pela obra".
- Perguntas de reflexão e frases de resumo são texto do sistema, não da obra.
