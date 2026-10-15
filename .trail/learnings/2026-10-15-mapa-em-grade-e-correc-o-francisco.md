---
title: Mapa em grade e correções conferidas com o mapa de referência de Francisco
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 26, tokens: 129228 }
touches:
  - "__tests__/components/numerology-grade.test.tsx"
  - backend/app/services/numerology_karma.py
  - backend/app/services/numerology_report.py
  - backend/tests/unit/test_numerology_report.py
  - src/components/numerology-report.tsx
  - src/components/numerology/grade.tsx
  - src/components/numerology/report-nav.tsx
  - src/services/api/types.ts
  - src/styles/numerology-report.css
  - "__tests__/components/numerology-landing.test.tsx"
---

## Decided
- Conferido o mapa do numerólogo Marcio Mussel (PDF de 31/08/2026) contra o sistema para o usuário alexandresobral2004@gmail.com (FRANCISCO ALEXANDRE ARAUJO ROCHA, 20/10/1981): nome, data, Alma 46→19→10→1, Personalidade 84→21→3, Caminho de Vida 49→13→4, cármicos 13 e 19, lições 2 e 7, ocorrências, realizações 3/3/6/2 (marcos 32/41/50/59), desafios 1/1/0/0, progressão 2024-2028 e maturidade 8 batem. Teste de regressão: test_mapa_de_referencia_de_francisco_confere_com_o_pdf.
- Dívidas cármicas agora saem de `karmic_origins` (numerology_report.py): lidas em cada passo da redução de Motivação, Eu Íntimo, Caminho do Destino, Expressão e dia do nascimento. Antes o relatório reduzia as partes antes de somar e perdia a 13 (49→13→4).
- Realizações: 2ª e 3ª duram 9 anos (R2 33-41, R3 42-50, R4 51+), como no mapa de referência. O exemplo da pág. 54 da obra (Machado) conta 10 anos (34-43); o campo `metodo` do relatório avisa dessa diferença.
- Relatório ganhou `grade` (build_grade) e a tela a seção «Seu mapa em grade» (numerology/grade.tsx): vibrações, progressão com o ano atual, barras de ocorrência e losango em SVG, com link «Em grade» na navegação.

## Tried and ruled out
- Ler o PDF com o Read (sem pdftoppm) ou Quartz do python: o PDF é imagem. Funcionou renderizar com PDFKit via swift (pdfpng.swift) e ler o PNG.
- Apagar regras CSS por regex em linha inteira (`.nr-teaser[^\n]*`) truncou linhas dentro de @media e quebrou o build do frontend sem aviso (o container antigo seguia no ar). Sempre conferir `docker compose ps`/o resultado do build e o balanço de chaves do CSS.

## Watch out
- Os desafios do relatório (3, método da obra) e do mapa em grade (4, método do mapa de referência) diferem de propósito; ambos aparecem na tela.
- Ainda não calculados (sem regra/fonte): Caráter, Tendências, Temperamento, Fundamento da Vida, Missão da Vida Atual, Saúde, Espiritualidade, Idade Numerológica e Essência.
- As histórias salvas ficam desatualizadas com a mudança das idades das realizações.
