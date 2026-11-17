---
title: Mapear onde o Jev já está integrado no backend
author: Francisco
date: 2026-11-12
branch: main
cost: { minutes: 1, tokens: 62793 }
touches:
  - backend/app/services/jev_service.py
  - backend/app/core/config.py
  - backend/app/services/ai_provider_service.py
---

## Decided
- Pedido "ativar skill Jev" aqui significa checar a integração existente, não configurar nada novo.
- Localizar a integração com `grep -rIl -i "jev\|typesafe"` (excluindo node_modules e .git) em vez de ler arquivos um a um.

## Tried and ruled out
- Nenhuma tentativa de chamada ao Jev nesta sessão: `curl` para api.typesafe.ai é bloqueado no modo automático, então só dá para checar o código.

## Watch out
- Serviço central: backend/app/services/jev_service.py. Configuração em backend/app/core/config.py e .env.example. Provedor em backend/app/services/ai_provider_service.py.
- Consumidores: chat_service.py, api/chat.py, horoscope/pipeline.py, horoscope/writer.py, numerology_ai.py, blog/pipeline.py, scheduler.py.
- A lista mostra onde o Jev é usado, não se a chamada funciona. Validar exige teste ao vivo feito pelo usuário (`! curl ...`), com a chave lida do .env.
