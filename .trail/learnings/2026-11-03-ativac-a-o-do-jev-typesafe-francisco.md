---
title: Ativação do Jev (TypeSafe) por TYPESAFE_API_KEY
author: Francisco
date: 2026-11-03
branch: main
cost: { minutes: 1, tokens: 35784 }
touches:
  - backend/app/core/config.py
  - backend/app/services/jev_service.py
---

## Decided
- O Jev é ligado só pela variável TYPESAFE_API_KEY (backend/app/core/config.py, função enabled() em backend/app/services/jev_service.py). Não há flag separada.
- Os pontos que usam o Jev: chat (chat_service), horóscopo diário (daily.py, horoscope.py), numerologia (numerology_ai.py) e checagem de nome no cadastro (readings.py). Sem a chave, esses fluxos seguem sem verificação.
- A chave vai no .env local e no Railway (produção), nunca no chat.

## Tried and ruled out
- Ler o .env para confirmar se a chave já existe foi bloqueado pelo classificador de credenciais. Use a configuração do ambiente ou peça ao usuário para confirmar, sem abrir o arquivo.

## Watch out
- Se o Jev reprovar ou estiver fora do ar, horoscope.py manda o rascunho para aprovação humana (jev_checked = False). Não é erro.
- Depois de mudar TYPESAFE_API_KEY é preciso reiniciar o backend (local) e fazer redeploy (Railway).
