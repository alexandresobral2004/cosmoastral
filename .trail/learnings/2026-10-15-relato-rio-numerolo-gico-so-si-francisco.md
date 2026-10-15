---
title: "Relatório numerológico: só sínteses próprias do livro, sem texto copiado"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 11, tokens: 169128 }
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
- Regra do usuário: NÃO reproduzir texto copiado do livro. Métodos e ideias podem ser usados; o que vai ao repositório são sínteses em palavras próprias, com a página de origem (backend/docs/numerologia/sintese_numerologia_pitagorica.json). Isto substitui a ideia anterior de extrair o texto literal.
- Relatório (backend/app/services/numerology_report.py, GET /api/numerology/report, componente src/components/numerology-report.tsx) segue o cap. 3 da obra de Roberto Machado (ABRAN): Motivação=vogais, Eu Íntimo=consoantes, Expressão=soma; cada nome reduzido a 1 dígito antes de somar; 11 e 22 não se reduzem no fim; ciclos aos 28/56 (C1=mês, C2=dia, C3=ano); desafios |dia−mês|, |mês−ano|, DM; realizações com fim da R1 em 36−CD; Ano Pessoal de aniversário a aniversário. Nenhum texto é gerado por IA.
- Desafio 0 tem tópico próprio na obra (págs. 173-174).

## Tried and ruled out
- O PDF tem dois avisos contraditórios (capa "domínio público" e p. 2 exigindo autorização para reprodução); por isso nada literal é versionado. O JSON literal de trabalho e o extrator foram descartados do repositório.
- O livro de Joy Woodward não foi usado nas sínteses.

## Watch out
- Não colocar PDFs nem texto literal dos livros no git (.gitignore já tem *.pdf).
- Sínteses novas devem seguir só o que a obra afirma; práticas espirituais (págs. 49-50) e técnicas avançadas (caps. 4-6) ainda não foram sintetizadas.
- Testes do backend rodam no container (sem pytest/venv local); __tests__/utils é ignorado pelo jest.
