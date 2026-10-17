---
title: "Eixo Nodal sem interpretação: mensagem genérica do RAG"
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 4, tokens: 54639 }
touches:
  - backend/app/services/rag_service_fastembed.py
  - src/components/dashboard-sections/lunar-nodes-section.tsx
---

## Decided
A frase "Não foi possível encontrar informações suficientes sobre este tema na base de conhecimento" sai de backend/app/services/rag_service_fastembed.py (get_interpretation, fallback final). Só aparece quando search() devolve vazio E a LocalKnowledgeBase também; falha da OpenAI não gera essa frase (cai no texto bruto dos documentos). A seção é src/components/dashboard-sections/lunar-nodes-section.tsx, que chama POST /api/interpretation (exige login, 401 sem token).
Hipótese principal: search() lança ValueError("Índice não carregado") ou o modelo fastembed não carrega; o erro é só impresso ("[RAG-FastEmbed] Erro na busca") e a mensagem genérica esconde a causa. Correção proposta (não aplicada): recarregar o índice ao falhar, mensagem de erro clara, e a seção usar o texto de reserva que já tem.

## Tried and ruled out
No container local cosmoastrologia-backend-1, busca com o prompt real (2,6k caracteres) devolve 12 resultados (3594 docs) e a geração com openai/gpt-4o-mini funciona. Não reproduz localmente; logs das últimas 14h sem chamadas de interpretação. Rota /api/interpretation/interpretation dá 404.

## Watch out
Provável que o erro tenha sido em produção: pedir ao usuário o log "[RAG-FastEmbed] Erro na busca" de lá. `docker exec ... env` é bloqueado pelo classificador (credenciais); testar o provedor via python sem imprimir chaves.
