---
title: Administração dentro do dashboard (blog e usuários) com is_admin no banco
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 20, tokens: 171555 }
touches:
  - "__tests__/components/dashboard/cosmos-dashboard.test.tsx"
  - app/admin/blog/page.tsx
  - app/admin/layout.tsx
  - backend/Dockerfile
  - backend/app/api/auth.py
  - backend/app/api/blog.py
  - backend/app/api/dependencies.py
  - backend/app/main.py
  - backend/app/models/database.py
  - backend/tests/integration/test_blog_pipeline_api.py
---

## Decided
- A administração do blog e dos usuários são seções do dashboard (activeSection `admin-blog` e `admin-usuarios`), mostradas só se `GET /api/admin/status` devolver is_admin. Não existe mais rota `/admin/*` no Next.
- Administrador = coluna `users.is_admin` OU e-mail em `ADMIN_EMAILS`. O de `ADMIN_EMAILS` é «fixo»: a tela não rebaixa nem exclui. Ninguém tira o próprio acesso, se desativa ou se exclui.
- `users.is_admin` e `users.is_premium` entram pela migração de colunas no `main.py` (não há Alembic). Premium é só um marcador; nada no produto o consulta ainda.
- Excluir usuário apaga explicitamente BirthChart, NumerologyPart, DailyGuidance, DailyEmailPref e PushSubscription (o SQLite local não aplica ON DELETE CASCADE).

## Tried and ruled out
- Página avulsa `/admin/blog` e item de menu que só fazia link para ela: o usuário não quer acesso fora do sistema.

## Watch out
- `PUT /api/auth/me` deixava trocar o e-mail para outro com caixa diferente («Boss@x») e herdar o acesso de `ADMIN_EMAILS`; agora a checagem ignora maiúsculas e recusa e-mails de admin fixo.
- `EmailStr` recusa domínios `.test`: nos testes use `@algo.example.com`.
- Nova tabela com `user_id` precisa entrar na lista de exclusão em `backend/app/api/admin_users.py`.
