---
title: "Numerologia cabalística: só como leitura simbólica, sem mudar o cálculo pitagórico"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 17, tokens: 96923 }
touches:
  - "__tests__/components/numerology-report.test.tsx"
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology-report.tsx
  - src/services/api/types.ts
  - backend/docs/numerologia/sintese_simbolismo_numerico.json
  - backend/app/api/interpretation/numerology.py
  - backend/docs/numerologia/sintese_numerologia_pitagorica.json
  - src/components/numerology-section.tsx
  - src/services/api/numerology-api.ts
---

## Decided
- Dos livros em docs/livros (ignorado pelo git), nenhum ensina cálculo cabalístico de nomes. Aproveitado sem mexer no cálculo: (1) simbologia dos números 0-12 de José Laércio do Egito, "Os Números" (backend/docs/numerologia/sintese_simbolismo_numerico.json), exibida como seção "Leitura simbólica", rotulada como outra tradição; (2) nota "Por que a tabela pitagórica" (Regina Maria Azevedo, pp. 14-18): a cabalística usa dezenas e centenas e altera o resultado.
- Todo texto é síntese em palavras próprias com página (numeração impressa; no PDF da Regina o índice é a página impressa + 1). Rótulo de páginas agrupa só páginas seguidas.

## Tried and ruled out
- Não lidos por falta de OCR (sem tesseract): Suely de Souza (fontes codificadas) e Johann Heyss (imagem digitalizada).
- Não adotados: números mestres 33 e 44 de Helena Sousa e a obra de Laércio cita 11/22/33, mas a obra-base (ABRAN) só usa 11 e 22; capítulos maçônicos e religiosos do Laércio ficaram de fora; 22 não tem entrada simbólica (não lido).

## Watch out
- A obra de Laércio mistura misticismo e religião; usar só o significado de cada número. Ela chama o 11 de "força" e "luta interior" ao mesmo tempo.
- Correspondências de Helena Sousa (cor, elemento, planeta, signo por número) seguem como candidatas, ainda não sintetizadas.
