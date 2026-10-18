---
title: "Cobrança, chat e grade numerológica: regras decididas e armadilhas"
author: Francisco
date: 2026-10-18
branch: main
cost: { minutes: 57, tokens: 764789 }
touches:
  - "__tests__/components/chat-section.test.tsx"
  - "__tests__/components/dashboard/cosmos-dashboard.test.tsx"
  - "__tests__/pages/dashboard-redirect.test.tsx"
  - app/dashboard/page.tsx
  - "app/interpretation/[topicId]/page.tsx"
  - app/onboarding/google/page.tsx
  - src/components/cosmos-dashboard.tsx
  - src/components/dashboard-sections/chat-section.tsx
  - src/components/dashboard-sections/index.ts
  - src/components/google-onboarding.tsx
---

## Decided
- Cancelar assinatura: nos 7 primeiros dias o acesso acaba e a assinatura fica marcada para reembolso (refund_due, feito à mão no painel do Mercado Pago); depois dos 7 dias o plano segue até next_payment_date. Nos 7 primeiros dias a cota de IA vale 30% (quota_for em services/plans.py).
- Chat só no plano Mestre; cota mensal em chat_usage (apagar a conversa não devolve a cota); o Jev confere cada resposta e, se reprovar, a 2ª tentativa usa o modelo de reserva; se nada passar, resposta segura que não conta.
- Sair só no menu lateral (rodapé fixo); logado sem mapa vai a /onboarding/google (conclui pela sessão, sem senha).
- Losango numerológico: fontes locais (ABRAN/Machado p.53-58, Heyss pdf 122-123, Regina/Stein p.25-26); citações conferidas contra o texto dos PDFs.

## Tried and ruled out
- Fontes da internet para pináculos e desafios: só páginas de SEO duplicadas; não usadas.
- Julgar cores no Chrome de teste: ele força escurecimento (div branco vira escuro); medir geometria e usar iframe de 390px para o celular.

## Watch out
- As obras divergem: ABRAN e Regina falam de 3 desafios; o sistema calcula 4 (|mês-ano| como 4º, sem apoio nos livros locais) e as idades dos desafios só existem na ABRAN, para outra fórmula do 2º. Fim das realizações varia 1 ano entre ABRAN e Heyss.
- A sessão do SQLAlchemy tem autoflush=False: dar db.flush() antes de consultar o que acabou de mudar.
- Railway pode deixar o deploy em "Awaiting approval" depois do push: aprovar no painel.
- As cotas (geracoes_ia_mes) são calculadas, mas ainda não aplicadas às gerações de IA.
