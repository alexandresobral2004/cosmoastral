---
title: "Logs do pagamento: logger.info some em produção, print aparece"
author: Francisco
date: 2026-10-19
branch: main
cost: { minutes: 7, tokens: 46122 }
touches:
  - backend/.coverage
  - backend/app/api/billing.py
  - backend/app/services/mercadopago_service.py
  - src/components/dashboard-sections/subscription-section.tsx
---

## Decided
O app não configura logging, então logger.info dos serviços não chega ao Railway (só WARNING+). mercadopago_service ganhou handler próprio em INFO (propagate mantido por causa do caplog nos testes); billing.py segue com print("[BILLING] ..."). Logs cobrem checkout, chamada ao MP (status, tempo, corpo da recusa), cancelamento, apply_preapproval e webhook (motivo do 401). No front, console [assinatura] com o prefixo da chave pública (APP_USR/TEST).

## Tried and ruled out
Rodar pytest local: faltam pydantic_settings e pytest-cov. No container, o código estava antigo (sem require_account); foi preciso docker cp de app/ e tests/ e rodar com -o addopts="".

## Watch out
Nunca logar MP_ACCESS_TOKEN, card_token_id ou e-mail completo (usar _mask_email). Ao validar em produção, comparar o prefixo da chave pública do front com o do token do backend.
