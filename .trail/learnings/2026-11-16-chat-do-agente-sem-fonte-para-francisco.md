---
title: "Chat do agente: SEM_FONTE para pergunta geral e planejamento do RAG"
author: Francisco
date: 2026-11-16
branch: main
cost: { minutes: 3, tokens: 62950 }
---

## Decided
- Planejamento (sem implementar) do chat: diagnóstico, decisões do usuário pendentes e fases 0 a 5 em chat, não em arquivo.
- Fase 0 antes de qualquer mudança: checar /health do índice em produção (só leitura) e rodar a busca localmente.

## Tried and ruled out
- Atribuir "Não encontrei isso nas fontes" a erro de sistema: é a resposta SEM_FONTE de chat_service.respond, que nem chama a IA quando a pergunta é geral e a busca volta vazia.
- Procurar o texto "erro ao consultar o agente" no código: não existe; os erros da tela são chat_ai_unavailable e "Não foi possível enviar agora".

## Watch out
- Liberar respostas gerais exige mudar também a conferência do Jev (check_chat_answer): sem fontes, a resposta seria reprovada.
- Causa de fundo provável é o índice RAG migrando para o bucket S3 (memória de 04/11, itens pendentes); ainda não confirmada.
- "Limpar conversa" já existe como link com confirmação em dois toques (chat-section.tsx:200); o pedido é só virar botão.
- Cota: a captura mostrou "Sem limite", o que sugere conta administrador; validar com conta comum.
