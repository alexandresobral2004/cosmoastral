---
title: "Base indisponível em produção: Dockerfile não copiava o índice do RAG"
author: Francisco
date: 2026-10-17
branch: main
cost: { minutes: 32, tokens: 87199 }
touches:
  - backend/Dockerfile
  - backend/app/services/rag_service_fastembed.py
  - "__tests__/components/lunar-nodes-section.test.tsx"
  - backend/app/services/astrology_calculator.py
  - src/components/dashboard-sections/lunar-nodes-section.tsx
  - docker-compose.yml
---

## Decided
Causa confirmada pelos logs do Railway (backend): "[RAG-Service] Índice não encontrado" seguido de "Erro na busca: Índice não carregado". O backend/Dockerfile de produção copia só app/, docs/ (alguns) e migrations/, e NÃO copiava backend/rag_index_fastembed/. Local funciona porque o docker-compose.yml monta a pasta como volume (linha 57). Correção: COPY rag_index_fastembed/ no Dockerfile. Testado: imagem construída sem volume carrega 3594 documentos e a busca retorna resultados.

## Tried and ruled out
Hipótese anterior (modelo BGE não baixa do Hugging Face): descartada, o log de produção mostra "Modelo BGE carregado com sucesso".

## Watch out
O ambiente tem RAILWAY_API_TOKEN inválido que sobrepõe o login do CLI: usar `env -u RAILWAY_API_TOKEN railway logs -s backend -n 3000` (serviços: backend, Postgres, cosmoastral). Qualquer pasta lida em tempo de execução precisa de COPY no Dockerfile, o volume do compose não existe em produção. A resposta anterior "A base de conhecimento está indisponível" (ea49447) é o sinal desse problema.
