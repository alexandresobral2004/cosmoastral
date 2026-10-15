---
title: OpenAI não inicializava no container do backend (imagem desatualizada)
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 1, tokens: 31912 }
---

## Decided
- O Dockerfile do backend instala `openai>=1.40.0` no Batch 6b e o requirements-prod.txt também. Se `openai` faltar no container, a causa é imagem antiga: rodar `docker compose build backend && docker compose up -d backend`.
- Verificar o provedor com `get_available_providers()` e `get_ai_provider()` em app/services/ai_provider*.py, dentro do container (`docker compose exec -T backend python -c ...`).

## Tried and ruled out
- Editar Dockerfile ou requirements: não era necessário, já estavam corretos.
- `curl` dentro do container: não existe na imagem; usar python para testes de saúde.

## Watch out
- Sem GROQ_API_KEY, a seção do mapa natal devolvia 503 antes da migração para o provedor abstrato; agora o padrão é AI_PROVIDER=openai (gpt-4o-mini).
- Chamada real à OpenAI ainda não foi testada de ponta a ponta.
