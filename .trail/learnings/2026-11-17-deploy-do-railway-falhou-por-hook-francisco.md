---
title: Deploy do Railway falhou por hook do fig no zsh; deploy da landing ainda não confirmado
author: Francisco
date: 2026-11-17
branch: main
cost: { minutes: 6, tokens: 62449 }
---

## Decided
- Não fazer deploy com `railway up` pelo shell interativo: o hook do fig em ~/.zprofile e ~/.zshrc falha com "IO error ... ~/.fig/bin/fig" (binário ausente).
- Tentar o deploy num shell limpo (`zsh -f`) e conferir `railway deployment list` logo depois; sem deployment novo, o caminho de fallback é o push para main (deploy automático pelo GitHub).

## Tried and ruled out
- `railway up --service cosmoastral --detach` no shell normal: erro do fig depois de subir o código; nenhum deployment novo foi criado.
- Background com `zsh -f`: exit 0, mas a lista de deployments continuou com 38c41032 (SUCCESS, 15:54) e fae440aa (REMOVED). Não houve deployment novo, então o deploy não está confirmado.

## Watch out
- `main` estava 2 commits à frente de origin/main (caab427, a02d7d6) quando a sessão terminou: o que está em produção pode não ser o último commit da landing.
- Não usar o exit code do `railway up` como prova de deploy; conferir a lista de deployments.
- Antes de dar push, decidir com o usuário, porque push dispara deploy de produção.
