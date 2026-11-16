---
title: "Chat: perguntas gerais e fases 2-3 (sem SEM_FONTE)"
author: Francisco
date: 2026-11-16
branch: main
cost: { minutes: 10, tokens: 32307 }
touches:
  - "__tests__/components/chat-section.test.tsx"
  - backend/app/services/chat_service.py
  - backend/tests/integration/test_chat_api.py
  - backend/tests/unit/test_chat_service.py
  - src/components/dashboard-sections/chat-section.tsx
  - src/styles/chat-section.css
---

## Decided
- O chat deixa de recusar perguntas sem fonte no RAG: a constante SEM_FONTE sai do chat_service e a pergunta vai ao LLM (fallback de conhecimento geral).
- O Jev recebe o marcador "Conhecimento Geral" no contexto de validação, para não rejeitar respostas gerais.
- Botão de limpar conversa fica visível; a classe chat-link é mantida para o botão de nova tentativa de erro.

## Tried and ruled out
- A recusa "Não encontrei" vinha de early return quando não havia fonte; manter o early return e só ajustar o prompt não bastava.
- Diagnóstico inicial de "Lua minguante" como falha de índice: o índice RAG tem 9.964 documentos, mas zero ocorrências de "minguante" e "crescente" (só "lua" genérico, 246 hits).

## Watch out
- Testes do backend exigem venv com sqlalchemy, numpy e pytest-cov; o ambiente do projeto pode não ter o interpretador (Python 3.12 funcionou no venv de scratch).
- O comando `timeout` não existe no macOS deste ambiente.
- Validação em produção ainda pendente: perguntar "O que significa Lua minguante?" e checar nos logs se a resposta saiu pelo LLM.
- Mudanças ainda não commitadas (chat_service.py, chat-section.tsx, testes e CSS).
