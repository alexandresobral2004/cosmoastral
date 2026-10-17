---
title: "Dockerfile do backend não lê requirements-prod.txt: dependências novas precisam entrar em lote"
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 8, tokens: 58110 }
touches:
  - "__tests__/components/dashboard/cosmos-dashboard.test.tsx"
  - app/admin/blog/page.tsx
  - app/admin/layout.tsx
  - "app/blog/[slug]/page.tsx"
  - backend/Dockerfile
  - backend/app/api/auth.py
  - backend/app/api/blog.py
  - backend/app/api/dependencies.py
  - backend/app/main.py
  - backend/app/models/database.py
---

## Decided
- backend/Dockerfile instala pacotes em lotes fixos (Batch 1..8) e só copia requirements-prod.txt sem usá-lo. Toda dependência nova precisa entrar também num lote do Dockerfile. Adicionado o Batch 7b: lxml, Pillow, pywebpush (blog e push diário quebravam em produção por ImportError, o "não gerou").
- Jev testado ao vivo no container (chave no .env, TYPESAFE_API_KEY): formato choice/answers.fidelidade confere; barra parágrafo que inventa e texto do dia fatalista.

## Tried and ruled out
- Subir os containers sem exportar BACKEND_PORT=8010 FRONTEND_PORT=3001: o compose cai em 8000/3000 e o frontend não sobe (3000 é do dev local). Não estão no .env.
- test_auth_login.py (12 falhas) e testes de RAG (precisam do serviço RAG) falham no container local por ambiente (sem provedor de e-mail, cadastro já vem verificado); não são regressão.

## Watch out
- Ao rodar chamadas de depuração na API local, o usuário criado fica no banco do container; apagar depois.
