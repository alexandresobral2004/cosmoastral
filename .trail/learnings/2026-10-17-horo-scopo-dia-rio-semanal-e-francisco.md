---
title: "Horóscopo diário, semanal e mensal do blog com Jev obrigatório"
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 83, tokens: 309183 }
touches:
  - "__tests__/components/dashboard/complete-birth-chart-section.test.tsx"
  - app/blog/page.tsx
  - app/sitemap.ts
  - backend/app/main.py
  - backend/app/models/database.py
  - backend/app/services/jev_service.py
  - backend/app/services/scheduler.py
  - backend/tests/unit/test_blog_selection_writer.py
  - src/components/birth-chart-wheel.tsx
  - src/components/blog-sidebar.tsx
---

## Decided
- Horóscopo por signo solar (12 signos × diário, semanal, mensal), cinco áreas fixas: amor, trabalho, emocional, futuro e família. Céu pela Swiss Ephemeris (services/horoscope/sky.py), casas por signos inteiros (casa 1 = o próprio signo) e foco por área em constants.AREA_HOUSES.
- Calendário: o job "horoscope" do scheduler roda todo dia às 7h de Brasília e só cria o que falta (diário todo dia, semanal na segunda, mensal no dia 1; a primeira rodada já cria os três). Edições antigas ficam no banco; as páginas mostram a mais recente.
- Tudo passa pelo Jev (pedido do Francisco): só vira PUBLICADO com aval explícito (jev_service.check_horoscope = True). Sem chave, Jev fora do ar ou reprovado, a edição fica RASCUNHO e o admin aprova (/api/admin/horoscope/{id}/publish). O texto-modelo de reserva também passa pelo Jev.
- Linguagem humanizada (pedido do Francisco): prompt com tom de amigo, exemplo do cotidiano por área, aberturas diferentes; trava reprova 3+ áreas com a mesma abertura. A recusa volta à IA como correção na tentativa seguinte (3 tentativas).
## Tried and ruled out
- Aprovar à mão 12 signos por dia: inviável; por isso travas + Jev + rascunho quando o Jev não aprova.
- Regex que barrava "investir": reprovava "investir tempo no relacionamento". Agora só investimento financeiro.
- Pedir ao modelo o mínimo exato de palavras: ele fica abaixo. O prompt pede acima (ASK_WORDS) e o validador exige o piso (WORDS).
## Watch out
- Em produção a rotina só roda com SCHEDULER_ENABLED em UMA instância, e com a chave da IA e TYPESAFE_API_KEY no Railway (sem o Jev nada é publicado).
- A IA já leu errado uma casa ("Sol em Libra ilumina a carreira", para Libra é a casa 1); as travas olham forma e vocabulário, não o acerto. Ler as primeiras edições antes de divulgar.
- Testes nunca devem chamar a IA de verdade: a rota /admin/horoscope/run usa get_ai_provider; um teste sem stub levou 361 s e fez 36 chamadas reais.
- O fixture dos testes apaga a tabela horoscopes do banco local.
