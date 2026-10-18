---
title: "Mercado Pago MCP, aplicação do webhook e ativação do Jev"
author: Francisco
date: 2026-10-18
branch: main
cost: { minutes: 5, tokens: 43492 }
touches:
  - backend/app/api/billing.py
---

## Decided
- MCP do Mercado Pago autenticado (OAuth) após reiniciar a sessão; `/mcp` só enxerga servidores registrados antes da sessão abrir.
- Aplicação escolhida pelo dono para a cobrança: `endorfinapp` (AppID 1171362489909787), sem webhook nem notificações até 18/10/2026. A conta também tem `Magobox` (7995050381836570); nenhuma é específica do CosmoAstrologia.
- Rota do webhook: `POST /api/billing/webhook/mercadopago` (backend/app/api/billing.py). Tópicos a registrar: subscription_preapproval, subscription_authorized_payment, payment.
- "Ativar o Jev" = carregar a skill `typesafe:typesafe-ai`; o hook jev-router.sh já roda por conta própria.

## Tried and ruled out
- Descobrir a URL pública do backend pelo repositório: só há o exemplo `seu-backend.railway.app`; `railway status` falha com RAILWAY_API_TOKEN inválido.

## Watch out
- save_webhook ainda não foi chamado: falta o domínio real do backend no Railway (`! railway login` ou o dono informa).
- Compartilhar a `endorfinapp` com o EndorfinApp faz os dois produtos disputarem a única URL de webhook da aplicação; o ideal é uma aplicação própria.
