---
title: "Formulário de leads voltou: a causa era build antigo da API, não a variável CORS_ORIGENS"
author: Francisco
date: 2026-11-18
branch: main
cost: { minutes: 11, tokens: 18481 }
touches:
  - README.md
  - "__tests__/components/personal-day-calculator.test.tsx"
  - "__tests__/services/ceu-de-hoje-content.test.ts"
  - "__tests__/services/numerology-cycles.test.ts"
  - app/numerologia/numero-do-dia/page.tsx
  - backend/Dockerfile.ml-priority
  - backend/Dockerfile.runtime-install
  - backend/app/api/interpretation/numerology.py
  - backend/app/services/astrology_calculator.py
  - backend/app/services/best_timing_calculator.py
---

## Decided
- A causa real do bloqueio CORS do formulário "Fale conosco" foi a API de leads (serviço api, projeto hubMonitor no Railway) rodando um build antigo, sem a lista de origens. A variável CORS_ORIGENS já estava correta (www e apex do cosmoastral.com.br). Ver o aprendizado de 17/11 sobre o CORS.
- O serviço api não está conectado ao GitHub, então o deploy é feito pela CLI, a partir de /Users/alexandrerocha/hubMonitor, com o commit do main (afd5b1a ou mais novo):
  railway up --service api --environment production --detach
- Depois do deploy, o teste que confirma: curl -s -D - -o /dev/null -H "Origin: https://www.cosmoastral.com.br" https://api-production-9390.up.railway.app/consentimento | grep -i access-control-allow-origin

## Tried and ruled out
- Alterar a variável CORS_ORIGENS e não redeployar: a resposta continuou sem o header. A variável só vale depois de um build com o código atual.
- Passar a URL pública em --service: o nome do serviço é "api" (railway status mostra o serviço linkado).

## Watch out
- railway up envia o diretório de trabalho, incluindo arquivos não rastreados (.claude/, apps/graft/, docs/). Confira o working tree antes de rodar.
- Se o header sumir de novo, o primeiro suspeito é o build antigo: confira o deployment em uso antes de mexer na variável.
