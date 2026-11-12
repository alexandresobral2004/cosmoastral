---
title: "Ativar a skill Jev numa sessão: checar a integração, não configurar"
author: Francisco
date: 2026-11-12
branch: feat/cards-dinamicos-home
cost: { minutes: 1, tokens: 34190 }
touches:
  - backend/app/services/jev_service.py
  - backend/app/core/config.py
---

## Decided
- "Ativar o Jev" nesta sessão significa checar a integração já existente, não configurar nada. O serviço está em backend/app/services/jev_service.py (endpoint api.typesafe.ai/v1/systemone) e a chave é lida em backend/app/core/config.py como TYPESAFE_API_KEY.
- Para confirmar que a chave está presente, basta verificar se a linha TYPESAFE_API_KEY do .env tem valor. Nunca imprimir o valor.

## Tried and ruled out
- grep com --include=*.py sem aspas falha no zsh com "no matches found" (o glob não expande). Usar grep -rln com o padrão entre aspas.

## Watch out
- No modo automático, curl para api.typesafe.ai é bloqueado. Para teste ao vivo, o usuário deve rodar `! curl ...` no prompt, ou sair do modo automático.
- A skill typesafe:typesafe-ai só orienta o desenho; a leitura das docs ao vivo (docs.typesafe.ai/llms.txt) depende de acesso à rede.
