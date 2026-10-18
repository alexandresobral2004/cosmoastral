---
title: Assinatura com cartão dentro do site (card_token_id) e tela de planos
author: Francisco
date: 2026-10-18
branch: main
cost: { minutes: 22, tokens: 112023 }
touches:
  - ".env.example"
  - backend/app/api/billing.py
  - backend/app/services/mercadopago_service.py
  - backend/tests/integration/test_billing_api.py
  - src/components/cosmos-dashboard.tsx
  - src/components/dashboard-sections/index.ts
  - src/i18n/translations.ts
  - src/services/api/index.ts
  - "__tests__/components/subscription-section.test.tsx"
  - src/components/dashboard-sections/subscription-section.tsx
---

## Decided
- Pagamento sem sair do site: o front tokeniza o cartão com os campos seguros do MercadoPago.js (CDN, sem npm) e o backend cria `POST /preapproval` com `card_token_id` e `status: authorized`; o plano é liberado na hora por `apply_preapproval`, sem esperar o webhook. Sem `card_token_id` continua o `init_point` (plano B).
- Chave pública em `NEXT_PUBLIC_MP_PUBLIC_KEY`, lida na hora do uso (não no carregamento do módulo, senão o jest com resetModules duplica o React). Sem ela a tela cai no checkout do Mercado Pago.
- Seção "Planos e assinatura" (`subscription-section.tsx`, menu `assinatura`) lista planos, paga com cartão e cancela com aviso dos 7 dias.
- Cartão recusado volta 402 com mensagem própria; o registro `pending` é apagado.

## Tried and ruled out
- Pix e boleto: assinatura recorrente do Mercado Pago só aceita cartão de crédito.
- Brick `CardPayment` via npm: campos seguros dão controle total do layout no celular sem dependência nova.

## Watch out
- O container backend NÃO monta o código do disco: para testar, `docker cp` dos arquivos para /app antes do pytest.
- No macOS `sed -i` exige `''`; com `&&` a falha derruba o resto do comando.
- Não validado com cartão real: falta a chave pública no `.env` e o `MP_WEBHOOK_SECRET` no Railway.
