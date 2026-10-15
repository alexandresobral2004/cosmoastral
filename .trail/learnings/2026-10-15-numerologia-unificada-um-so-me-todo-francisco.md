---
title: "Numerologia unificada: um só método, sem repetição e com leitura pelo nome"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 15, tokens: 88874 }
touches:
  - backend/app/api/interpretation/numerology.py
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology-report.tsx
  - src/components/numerology-section.tsx
  - backend/app/services/numerology_letters.py
  - backend/docs/numerologia/sintese_leitura_do_nome.json
  - backend/tests/unit/test_numerology_letters.py
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/services/numerology_ai.py
---

## Decided
- Mapa rápido (/numerology/map e /numerology/interpretation) agora usa calculate_unified_map (numerology_report.py): mesmo cálculo ABRAN do relatório, mantendo o formato de resposta antigo (life_path, soul, pinnacles...). Pináculos viram as 4 realizações, desafios D1/D2/DM, ciclo e ano pessoal atuais; aniversário e grade de nascimento seguem do cálculo antigo. NumerologyCalculator antigo ficou intacto.
- dedupe_sections garante que nenhum texto apareça duas vezes no relatório: o primeiro lugar mantém o texto e os demais viram uma remissão única ("Em «X», os significados da vibração N já foram apresentados em «Y»"). Teste cobre 3 nomes.
- Seção "Leitura pelo seu nome": letras-chave (pedra angular, desejo instintivo, número-chave, sobrenome), tabela de inclusão (ausentes = carma, mais de 3 = tendências ocultas), planos de expressão (Strayhorn via Regina Azevedo, pp. 22-29) e trânsito de letras (cada letra rege tantos anos quanto o seu valor), este último sem leitura detalhada nas obras, marcado como texto do sistema.

## Tried and ruled out
- Manter os dois métodos só com rótulo (decisão anterior) foi substituído pela unificação a pedido do usuário.

## Watch out
- A IA não citou a seção do nome na interpretação; o prompt lista seções fixas.
- Exemplo "Fernando da Silva" do livro valida o cálculo de letras (6, 5, 5, 5; ausentes 2, 7, 8).
