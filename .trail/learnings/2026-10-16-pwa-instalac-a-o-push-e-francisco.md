---
title: "PWA: instalação, push e abas no rodapé (iPhone e Android)"
author: Francisco
date: 2026-10-16
branch: main
cost: { minutes: 60, tokens: 400647 }
touches:
  - app/layout.tsx
  - backend/app/core/config.py
  - backend/app/main.py
  - backend/app/models/database.py
  - backend/app/services/scheduler.py
  - backend/requirements-prod.txt
  - backend/requirements.txt
  - backend/tests/unit/test_blog_selection_writer.py
  - next.config.mjs
  - src/components/cosmos-dashboard.tsx
---

## Decided
- Manifesto em app/manifest.ts, service worker em public/sw.js (offline.html, cache só de /_next/static e /icons, nunca HTML nem /api) e ícones gerados com Pillow em public/icons. O sw.js sai com Cache-Control no-cache (next.config.mjs).
- Convites só no dashboard (depois do login) e só em celular: Android abre o diálogo nativo guardando o beforeinstallprompt; iPhone/Safari não tem API, então mostra o passo a passo (Compartilhar > Adicionar à Tela de Início). Dispensa por 14 dias em localStorage.
- Push: Web Push com VAPID (pywebpush). Chave pública vem de GET /api/push/public-key (sem NEXT_PUBLIC no build); a privada só no Railway. Cadastro por aparelho em push_subscriptions; envio diário às 10h UTC pelo scheduler interno, uma vez por dia por aparelho, apagando endpoint 404/410.
- O pedido de permissão só roda dentro do toque do botão (exigência do iOS) e, no iPhone, só com o app instalado (PushManager não existe na aba do Safari).
- Painel do mapa usa container queries (largura do painel, não da tela): o dashboard tem barra lateral e o media query espremia as colunas.
## Tried and ruled out
- Pedir permissão de push ao abrir o site: bloqueado no iOS e hostil no Android.
- atob com chave de teste de 9 caracteres falha (padding): em testes use chave com tamanho múltiplo de 4 válido.
## Watch out
- Push no iPhone exige iOS 16.4+ e app na tela inicial.
- SCHEDULER_ENABLED em mais de uma instância duplica e-mail e push da manhã.
- Os ícones e a tela instalada não foram vistos em aparelho real; conferir no celular depois do deploy.
