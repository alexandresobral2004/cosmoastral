---
title: "Confirmação do cadastro por código: 5 minutos e 5 tentativas"
author: Francisco
date: 2026-10-21
branch: main
cost: { minutes: 7, tokens: 52529 }
touches:
  - "__tests__/components/auth/email-verification-modal.test.tsx"
  - backend/.coverage
  - backend/app/api/auth.py
  - backend/app/main.py
  - backend/app/models/database.py
  - backend/app/services/email_service.py
  - src/components/auth-portal.tsx
  - src/components/email-verification-modal.tsx
  - backend/tests/integration/test_email_verification.py
---

## Decided
- O envio do código de 6 dígitos já existia (PendingRegistration + Resend, EMAIL_VERIFICATION_ENABLED ligado por padrão; em produção a variável não está definida, então vale o padrão).
- Validade do código: 5 minutos (decisão do Francisco em 21/10), em CODE_TTL_MINUTES (backend/app/services/email_service.py); o modal usa CODE_TTL_SECONDS e mostra m:ss.
- CODE_MAX_ATTEMPTS = 5 em backend/app/api/auth.py: na 5ª tentativa errada o código vence; o reenvio zera pending_registrations.failed_attempts (coluna migrada no startup).
- Código vencido não apaga mais o pendente: a pessoa pede outro. Cadastrar de novo com o mesmo e-mail substitui o pendente (antes travava até vencer).

## Tried and ruled out
- 1 minuto de validade: o e-mail atrasa ou cai no spam, e a pessoa ficava travada.

## Watch out
- tests/unit/test_auth_login.py já falhava (12 testes) porque o container local roda com EMAIL_VERIFICATION_ENABLED=false (docker-compose); os testes novos ficam em tests/integration/test_email_verification.py e ligam a flag com monkeypatch.
- Não há como confirmar a entrega real sem cadastrar em produção: testar com um e-mail próprio depois do deploy e apagar a conta pelo painel admin.
