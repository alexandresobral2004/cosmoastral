---
title: Formulário de leads da landing bloqueado por CORS na API hubMonitor
author: Francisco
date: 2026-11-17
branch: main
cost: { minutes: 2, tokens: 52937 }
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
- O formulário "Fale conosco" da landing é o script lead.js do hubMonitor, embutido em src/components/landing-page.tsx (seção #contato). O código deste repo só embute; a lógica está no hubMonitor.
- Diagnóstico de produção feito só com curl, sem enviar lead: a API precisa devolver access-control-allow-origin para https://www.cosmoastral.com.br.

## Tried and ruled out
- Verificar o formulário pelo código: lead.js valida campos, aceite, honeypot e trata 201/400/403/429. Está correto.
- `railway variables` não listou CORS_ORIGENS (talvez o serviço não esteja linkado ou a variável esteja em outro lugar); não dá para confirmar o valor por essa CLI.

## Watch out
- Sintoma: o botão fica desabilitado e aparece "Formulário indisponível no momento". Causa: GET /consentimento e o preflight de /leads sem access-control-allow-origin. O header depende de CORS_ORIGENS no serviço da API em hubMonitor (apps/api/src/presentation/http/app.ts:106, lista separada por vírgula).
- Verificar com: curl -s -D - -o /dev/null -H "Origin: https://www.cosmoastral.com.br" https://api-production-9390.up.railway.app/consentimento | grep -i access-control-allow-origin
- Não enviar lead de teste em produção para validar; o endpoint grava dados reais.
