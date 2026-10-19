---
title: "Erro genérico ao assinar: MercadoPago.js rejeita com lista, não com Error"
author: Francisco
date: 2026-10-19
branch: main
cost: { minutes: 11, tokens: 40131 }
touches:
  - backend/.coverage
  - src/components/dashboard-sections/subscription-section.tsx
  - backend/app/services/paywall.py
---

## Decided
O texto "Não foi possível concluir o pagamento. Tente novamente." em subscription-section.tsx é só o fallback do errorText, quando o valor lançado não é Error com message. errorText agora lê o formato [{code, message}] do createCardToken (MercadoPago.js) e o submit faz console.error do erro bruto.

## Tried and ruled out
Os 402 em /api/daily-guidance, /api/best-timing etc. não são a causa: vêm do paywall do plano grátis (PAYWALL_DETAIL em backend/app/services/paywall.py) e são esperados para quem ainda não assinou. Erros do backend no checkout (402 "O cartão não foi aprovado", 503, 502) chegam ao usuário com mensagem específica, então não geram o texto genérico.

## Watch out
Causa raiz ainda não confirmada: pendente o erro real depois do deploy. Conferir se NEXT_PUBLIC_MP_PUBLIC_KEY entrou no build do front e se a chave pública é do mesmo ambiente (produção ou teste) do token do backend. Se o erro for do backend, o log é "[BILLING] Falha ao criar assinatura".
