---
title: Dívidas cármicas com texto da obra e interpretação por IA por demanda
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 15, tokens: 90682 }
touches:
  - backend/app/services/numerology_ai.py
  - backend/tests/unit/test_numerology_ai.py
  - "__tests__/components/numerology-karmic-debts.test.tsx"
  - src/components/numerology-section.tsx
  - src/components/numerology/karmic-debts.tsx
  - src/services/api/numerology-api.ts
  - src/services/api/types.ts
  - src/styles/numerology-report.css
  - backend/app/api/interpretation/numerology.py
  - backend/app/services/numerology_karma.py
---

## Decided
- Única fonte das dívidas 13/4, 14/5, 16/7 e 19/1 nos livros: Joy Woodward, "O Livro da Numerologia" (pp. 26-29 do PDF). A síntese em palavras próprias está em backend/docs/numerologia/sintese_dividas_carmicas.json. Os textos fixos que estavam em numerology-section.tsx (pt/en) não vinham de nenhuma fonte e foram removidos.
- GET /api/numerology/karmic-debts devolve o texto da obra (sempre visível), onde a dívida aparece (Caminho do Destino, Expressão, Motivação, Eu Íntimo, Dia do nascimento) e a interpretação salva. POST /karmic-debts/{n}/interpretation gera UMA dívida por demanda (404 se não está no mapa). Salva em numerology_parts com part="karma13" etc.; mesmo hash/Jev/validação de fontes da história do mapa (write_part com `facts` próprio).
- Tela: src/components/numerology/karmic-debts.tsx; botão `nr-btn nr-btn-primary` com "✦" e frase de dica ("use o botão ✦ Gerar a interpretação"), para a pessoa reconhecer o que é botão.

## Tried and ruled out
- Pedir a interpretação sem a vibração do número reduzido: `reduced(19)` dava 10 (e não 1) numa primeira versão, o que apontava a vibração errada; o teste pegou.
- `check_karmic_debt` devolve duplicados (dia 16 e Eu Íntimo 16 => [16, 16]); `debts_of` deduplica.

## Watch out
- Só o Woodward tem o tema: Machado, Regina Maria e os demais não. Não completar com texto de outra tradição sem fonte.
- A IA ainda escapa de linguagem de gênero ("atraído", "afastá-lo"): a regra 6 e `neutralize` (enclítico -lo/-la) cobrem os casos vistos, não todos.
- O usuário de teste não tem dívida cármica (o endpoint responde lista vazia); para testar, usar nome/data com dívida, como Ana Maria Lima, 16/03/1990 (16/7).
