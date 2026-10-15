---
title: "Handoff: OpenAI, Jev e refatorações pendentes"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 48, tokens: 684149 }
touches:
  - ".env.example"
  - backend/Dockerfile
  - backend/app/api/interpretation/planets.py
  - backend/app/api/interpretation/rag_queries.py
  - backend/app/api/interpretation/synastry.py
  - backend/app/core/config.py
  - backend/app/services/ai_cache.py
  - backend/app/services/ai_provider_service.py
  - backend/app/services/rag_service_fastembed.py
  - backend/requirements-prod.txt
---

## Decided
- Estado: sistema roda em containers (Postgres + backend + frontend). Subir: `FRONTEND_PORT=3001 BACKEND_PORT=8010 docker compose up -d` (3000/8000 são do dev local do dono). Front http://localhost:3001, API :8010/docs. Usuário de teste: usuario.teste@example.com / Teste@1234.
- IA: OpenAIProvider configurável (AI_PROVIDER, OPENAI_API_KEY, OPENAI_MODEL=gpt-4o-mini); `get_ai_provider` honra AI_PROVIDER e cai para outro provedor com chave; rotas não passam mais `model=`; RAG usa o provedor genérico. A chave NÃO foi enviada: o dono vai criar `.env` na raiz (gitignored) e pedir para reiniciar o backend. Sem chave, "Análise Completa" do mapa responde 503 (o mapa em si é calculado).
- Login por cookie httpOnly já funciona no Docker (NEXT_PUBLIC_AUTH_MODE=cookie + proxy BACKEND_URL em next.config.mjs). Chrome do dono precisou limpar dados de localhost.
- Jev (TypeSafe): docs lidas (SDK `pip install typesafe-sdk`, env TYPESAFE_API_KEY, `client.system_one(state, questions)` com Noul/Choice/Score; resposta em `response.answers[id]`, modelo do cookbook `jev-1.12`). Plano: módulo app/services/jev_service.py (opcional, desligado sem chave) com (a) verificação da saída da LLM contra o mapa pré-calculado (Noul "inventa posicionamentos", "aconselhamento médico/determinista"), com 1 retry corretivo e metadados no response; (b) guarda de prompt-injection em custom_query/nome/local. Ainda NÃO implementado. Faltava ler a doc do cliente síncrono (timeouts/retry) e models.md.

## Tried and ruled out
- Pedidos ainda não iniciados: quebrar auth-portal.tsx (1,4k linhas), numerology-section.tsx (1,3k) e as calculadoras (transits, best_timing, precomputed_chart_engine, swiss_ephemeris) em arquivos menores, e VERIFICAR se as fórmulas astrológicas/numerológicas estão corretas (comparar com Swiss Ephemeris e referências; numerologia pitagórica).
- JWT sem expiração e SECRET_KEY padrão sem abortar o boot: decisões do dono pendentes.

## Watch out
- 3 commits locais não enviados ao GitHub (c9d74d6, 08e8463, 182f37b); main remoto está em a707a74.
- Imagem do backend não tinha o pacote openai (corrigido no Dockerfile/requirements-prod).
- Nunca peça a chave de API no chat: orientar a editar o .env.
