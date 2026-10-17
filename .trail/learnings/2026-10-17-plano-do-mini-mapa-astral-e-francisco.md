---
title: Plano do mini mapa astral e numerológico no blog com envio por e-mail e Jev
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 4, tokens: 75619 }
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
- Plano (ainda não implementado, aguardando 4 decisões do Francisco): formulário público no blog (barra lateral, fim do artigo e páginas /blog/mapa-astral-gratis e /blog/numerologia-gratis) que envia o mini mapa por e-mail via Resend.
- Fase 1 usa só textos curados (local_knowledge_base e livros da numerologia): custo de IA zero e sem alucinação. Cálculo reaproveita swiss_ephemeris_calculator.calculate_birth_chart e numerology_report.calculate_unified_map.
- Jev entra como Noul na validação do campo nome (J1, com regex antes). Fidelidade de parágrafo por IA (jev_service.check_many) e escolha de local entre candidatos ficam para fase opcional. Falha aberta, gravando probabilidades para calibrar limiares com dados reais.
- Backend novo: api/readings.py (rotas públicas, 202 + envio em segundo plano), services/mini_reading.py (puro), tabela ReadingLead, e extrair send_html do email_service.

## Tried and ruled out
- Pedir hora e local para a numerologia: não entram no cálculo, então o formulário numerológico só pede nome, data e e-mail.
- Jev para typo de e-mail: regra de código resolve (gmial.com, MX, descartáveis).

## Watch out
- email_service._build_html interpola o nome sem html.escape: ao reaproveitar para o mini mapa, escapar o nome (injeção de HTML em e-mail do nosso domínio).
- rate_limit.SlidingWindowLimiter é em memória por processo; com mais de uma instância precisa de Redis.
- Sem hora de nascimento, omitir o Ascendente e avisar que a Lua pode mudar de signo.
- Não pôr data de nascimento em URL; usar token assinado (padrão de daily_email_service.unsubscribe_token) para pré-preencher o cadastro.
- TYPESAFE_API_KEY precisa estar no .env e no Railway; nesta sessão não houve chamada ao vivo ao Jev.
