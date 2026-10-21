---
title: Plano liberado pelo admin (upgrade sobre a assinatura)
author: Francisco
date: 2026-10-21
branch: main
cost: { minutes: 24, tokens: 91690 }
touches:
  - "__tests__/admin/admin-users-section.test.tsx"
  - backend/.coverage
  - backend/app/api/admin_users.py
  - backend/app/main.py
  - backend/app/models/database.py
  - backend/app/services/plans.py
  - backend/tests/integration/test_admin_users_api.py
  - src/components/admin/admin-users-section.tsx
  - src/services/api/admin-api.ts
  - src/styles/admin.css
---

## Decided
- Coluna users.plan_granted (essencial/completo/mestre; NULL = nenhum), migrada no startup em backend/app/main.py junto de plan/plan_until.
- plan_of (backend/app/services/plans.py): admins (is_admin ou fixos em ADMIN_EMAILS) valem Mestre; o plano liberado só vale enquanto a assinatura estiver paga (decisão do Francisco em 21/10). Cancelou ou o cartão falhou: volta ao plano pago ou ao gratuito, e o liberado fica guardado.
- PATCH /api/admin/users/{id} aceita plan_granted; "free" limpa. A lista devolve plan_paid e plan_granted. Na tela, seletor "Plano liberado", travado para admins.
- recompute_user_plan (webhook do Mercado Pago) só mexe em plan/plan_until, nunca em plan_granted.

## Tried and ruled out
- Plano liberado sem prazo: quem cancelasse o Essencial ficaria no Mestre de graça.
- Gravar o upgrade direto em users.plan: o próximo webhook sobrescreveria.

## Watch out
- Antes, admins fixos (só ADMIN_EMAILS, sem is_admin) caíam no plano free em plan_of: passavam no paywall, mas sem chat e com a cota de IA do grátis.
- is_premium continua independente: vale Completo mesmo sem assinatura.
