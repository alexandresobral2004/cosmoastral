---
title: Mini mapas do blog com confirmação por e-mail para captar leads
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 84, tokens: 375217 }
touches:
  - ".env.example"
  - "__tests__/components/dashboard/cosmos-dashboard.test.tsx"
  - app/admin/blog/page.tsx
  - app/admin/layout.tsx
  - "app/blog/[slug]/page.tsx"
  - app/blog/page.tsx
  - backend/Dockerfile
  - backend/app/api/auth.py
  - backend/app/api/blog.py
  - backend/app/api/dependencies.py
---

## Decided
- Implementado o plano do mini mapa: /blog/mapa-astral-gratis e /blog/numerologia-gratis (formulário MiniMapForm), rotas POST /api/readings/astral e /numerology (api/readings.py), services/mini_reading.py (textos curados, sem IA), tabela ReadingLead. Menu lateral e CTA do artigo apontam para as páginas.
- Os mapas servem para captar leads (pedido do Francisco). Por isso há confirmação em duas etapas: o pedido só envia um link assinado (HMAC, padrão do unsubscribe_token); o mapa sai e o lead conta (confirmed_at) depois do clique, uma única vez. Listagem e CSV do admin (/api/admin/leads, /leads.csv) só trazem confirmados; o CSV só quem marcou a caixa de novidades (separada e desmarcada por padrão, LGPD).
- Jev entra no nome (jev_service.check_name, falha aberta, loga as probabilidades). Regras de código para e-mail: typos (gmial.com) e descartáveis.
## Tried and ruled out
- Enviar o mapa direto no pedido: qualquer pessoa faria o domínio mandar e-mail a terceiros, enchendo a lista de falsos e prejudicando a reputação do Resend.
## Watch out
- O link de confirmação usa PUBLIC_API_URL (em dev aponta para a API de produção): para testar local, chame o /api/readings/confirm direto.
- O limitador de pedidos é em memória por processo; com mais de uma instância precisa de Redis.
- A tabela reading_leads é nova: create_all a cria; em ambiente que já tenha uma versão antiga, dropar ou migrar (colunas latitude, longitude, confirmed_at).
- Não há tela de leads no dashboard ainda, só a API e o CSV.
