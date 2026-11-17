---
title: "Push de main com trail check em conflito: falsos positivos da landing e docs do Play"
author: Francisco
date: 2026-11-17
branch: main
cost: { minutes: 7, tokens: 82146 }
touches:
  - app/page.tsx
  - app/landing-client.tsx
  - "__tests__/components/landing-page.test.tsx"
  - docs/plano-google-play.md
---

## Decided
- Para o item "estado do CosmoAstrologia", o usuário escolheu só o push dos 4 commits locais (a02d7d6, caab427, 19b62af, f1e6420) para origin/main, sem reescrever histórico.
- A chave OPENAI_API_KEY já existe no .env da raiz; a pendência antiga de criar o .env não vale mais.

## Tried and ruled out
- Não corrigir os conflitos do trail check antes do push: o usuário pediu só o push, e reescrever commits já enviados não era o pedido.

## Watch out
- trail check acusou 20 conflitos ao enviar: os da landing (app/page.tsx, app/landing-client.tsx, __tests__/components/landing-page.test.tsx) são falsos positivos, porque a learning de 16/11 manda montar LandingPageClient com sky={null}, que é o que o código faz. Os outros são palavras comuns casando com learnings antigas em docs/plano-google-play.md e subscription-section.tsx. Revisar antes de abrir PR.
- Memórias pessoais ficam desatualizadas (chave OpenAI, push pendente): conferir com git status e git log antes de confiar nelas.
