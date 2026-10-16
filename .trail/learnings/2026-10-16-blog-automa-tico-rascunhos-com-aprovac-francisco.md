---
title: "Blog automático: rascunhos com aprovação, curadoria interpretada e agendador interno"
author: Francisco
date: 2026-10-16
branch: main
cost: { minutes: 60, tokens: 428059 }
touches:
  - app/sitemap.ts
  - backend/app/api/blog.py
  - backend/app/core/config.py
  - backend/app/services/blog/pipeline.py
  - backend/app/services/blog/topics.py
  - backend/app/services/blog/writer.py
  - app/admin/blog/page.tsx
  - app/admin/layout.tsx
  - "app/blog/[slug]/page.tsx"
  - app/blog/page.tsx
---

## Decided
- Portado o robô do gymapp para FastAPI (backend/app/services/blog/): céu da semana (dados da Swiss Ephemeris), um tema perene por rodada (roteiro fixo em topics.py) e curadoria de feeds de referência (EarthSky, NASA, Space.com, Live Science, BBC Brasil, CNN Brasil). Tudo nasce RASCUNHO; só o admin (ADMIN_EMAILS) publica em /admin/blog.
- A IA recebe o texto da matéria (só como leitura) e interpreta. Travas: 450+ palavras, 7 palavras copiadas, números fora do material, fatalismo, clichês, e o Jev confere cada parágrafo (material em pedaços de 1200 caracteres).
- Agendador interno por thread (services/scheduler.py), 10h UTC, ligado por SCHEDULER_ENABLED em uma instância só. Substitui o cron externo do e-mail da manhã.
- Capas geradas pela API de imagens, gravadas no banco (disco do Railway não persiste), com rodízio de estilos para não repetir; rejeitar mantém o registro para não regerar a mesma matéria.
## Tried and ruled out
- gpt-4o-mini no texto: escreve curto e erra cliché e tamanho; descartava tudo. Use BLOG_MODEL=gpt-4o (3 de 3 aprovados).
- Pedir 100 a 160 caracteres na descrição: o modelo conta mal; hoje há correção determinística (fix_description).
- Céu da semana só com posições: o Jev marcava 15 parágrafos como inventados; o glossário tradicional no material baixou para 1.
- cafeastrology.com/feed devolve 403 (fonte ignorada sem derrubar a rodada).
## Watch out
- As travas conferem a forma, não o acerto da interpretação nem a fonte citada: o admin precisa comparar com a matéria original antes de publicar.
- Ligar SCHEDULER_ENABLED em mais de uma instância duplica o e-mail da manhã (o robô é protegido pela última rodada).
