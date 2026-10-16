---
title: Troca do remoto para cosmoastral e push bloqueado por segredos no histórico
author: Francisco
date: 2026-10-16
branch: main
cost: { minutes: 4, tokens: 37655 }
touches:
  - docs/RAILWAY_STATUS_ATUAL.md
  - docs/RAILWAY_VARIAVEIS_AMBIENTE.md
---

## Decided
- origin trocado para https://github.com/alexandresobral2004/cosmoastral.git (antes alexsobralifce/CosmoAstrologia).
- O remoto novo tinha só um "Initial commit" (README) sem histórico em comum: mesclado com `--allow-unrelated-histories`, mantendo o README do projeto (`checkout --ours`). Sem force push.

## Tried and ruled out
- Push direto: 403 (credencial era alexsobralifce, sem permissão no repositório novo); depois rejeitado por histórico divergente; depois recusado pelo GitHub Push Protection.
- Liberar os segredos pelos links de unblock do GitHub: descartado, enviaria as chaves ao repositório novo.

## Watch out
- Há chaves reais em commits antigos (Resend em RAILWAY_CONFIGURAR_RESEND.md, Groq em docs/RAILWAY_STATUS_ATUAL.md, Sendinblue/Brevo em backend/RESUMO_MIGRACAO_BREVO.md e docs/RAILWAY_VARIAVEIS_AMBIENTE.md). Revogar e recriar as chaves e reescrever o histórico (git filter-repo --replace-text) antes de empurrar. A lista do GitHub pode estar incompleta.
- `trail check` acusa conflitos falsos por casar com os próprios learnings.
