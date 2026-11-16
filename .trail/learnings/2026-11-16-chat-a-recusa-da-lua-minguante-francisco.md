---
title: "Chat: a recusa da Lua minguante vinha da IA, não do código; Fase 2 aberta"
author: Francisco
date: 2026-11-16
branch: main
cost: { minutes: 20, tokens: 101500 }
touches:
  - backend/app/services/chat_service.py
  - backend/tests/integration/test_chat_api.py
  - backend/tests/unit/test_chat_service.py
---

## Decided
- Pergunta geral sem trecho do RAG agora chama a IA e responde pelo conhecimento geral, marcado como tal no prompt. Removida a constante SEM_FONTE e o retorno sem_fonte.
- Contexto enviado ao Jev, sem fonte, avisa que conhecimento geral é permitido e que invenção sobre a pessoa não.

## Tried and ruled out
- Atribuir a frase "Não encontrei isso nas fontes do sistema" a SEM_FONTE: o texto da captura é diferente da constante. Quem escreveu foi a IA, pela regra do prompt que mandava recusar sem fonte.
- Culpar o índice não carregado: em produção /health mostra rag_carregado true e 9.964 documentos; a busca voltou 12 trechos de astrologia, sem nenhum sobre minguante.

## Watch out
- O Jev ainda confere respostas gerais; não medi quantas são reprovadas. Os logs de produção não mostraram linhas do Jev no chat, então não dá para medir por eles agora.
- Testes do backend: o .venv do projeto está sem interpretador. Rodei com um venv de rascunho em Python 3.12. 28 falhas são anteriores (auth_login, rag_integration, readings, email) e dois módulos não importam sem swisseph.
