---
title: "Numerologia em grade: regras de cálculo conferidas contra um mapa de referência"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 2, tokens: 6932 }
touches:
  - backend/app/api/interpretation/numerology.py
  - src/components/numerology-section.tsx
  - src/services/api/numerology-api.ts
  - src/services/api/types.ts
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/services/numerology_grid.py
  - backend/app/services/numerology_report.py
  - backend/docs/numerologia/sintese_numerologia_pitagorica.json
  - backend/tests/unit/test_numerology_grid.py
  - backend/tests/unit/test_numerology_report.py
---

## Decided
- Cálculo em grade em backend/app/services/numerology_grid.py (testes: backend/tests/unit/test_numerology_grid.py, nome e data fictícios). Regras conferidas contra um mapa numerológico de referência real:
  - Alma/Personalidade = [total das letras, soma dos totais reduzidos de cada nome, ...redução]. Caminho de Vida = dia + mês + soma dos dígitos do ano, sem reduzir antes. Cadeias não param em 11/22/33.
  - Números cármicos = 13/14/16/19 presentes nas cadeias. Lições cármicas = dígitos ausentes no nome. Tabela de ocorrência conta só as letras do nome.
  - Pináculos: 1º termina em 36 − Caminho de Vida, demais +9 anos, o mapa de referência rotula o 4º até +27. Desafios: 4 valores (|mês−dia|, |dia−ano|, |c1−c2|, |mês−ano|).
  - Progressão: colunas são anos; idade física = ano − nascimento; ano pessoal sem manter 11; trânsito de letra = cada letra do nome dura o seu valor em anos desde a idade 0.
- Nunca exibir o nome do titular do mapa de exemplo nem a marca do numerólogo autor dele: era só referência de formato.

## Tried and ruled out
- Itens sem regra confirmada em nenhuma fonte consultada: Caráter, Tendências, Temperamento, Fundamento da Vida, Missão da Vida Atual, Saúde, Espiritualidade, Idade Numerológica e Essência. Não calcular sem fonte.
- numerology_calculator.py antigo segue outra escola (faixas fixas, 3 desafios) e não foi alterado.

## Watch out
- Ainda não há endpoint nem tela da grade; só o cálculo.
- PDFs sem camada de texto: converter com `sips -s format png` para ler. Livros com texto: pypdf em venv isolada fora do repositório.
