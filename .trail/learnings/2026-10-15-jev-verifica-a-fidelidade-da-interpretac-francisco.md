---
title: Jev verifica a fidelidade da interpretação numerológica por IA
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 2, tokens: 55599 }
touches:
  - ".env.example"
  - backend/app/api/interpretation/numerology.py
  - backend/app/core/config.py
  - backend/app/services/jev_service.py
  - backend/app/services/numerology_ai.py
  - backend/tests/unit/test_numerology_ai.py
  - docker-compose.yml
---

## Decided
- backend/app/services/jev_service.py chama o System One do Jev (POST https://api.typesafe.ai/v1/systemone, via httpx, sem SDK) com uma pergunta choice "fiel"/"inventa" por parágrafo, contra os textos das fontes citadas. Descarta só se "inventa" com confiança >= 0,6.
- Falha aberta: sem TYPESAFE_API_KEY ou com erro de rede, tudo é mantido e a validação por marcadores [F#] segue valendo. A resposta traz `verificado_por_jev`.
- numerology_ai.interpret recebe `check_many` opcional (injeção de dependência), então os testes usam um Jev falso.

## Tried and ruled out
- Rodar pytest local: o conftest importa dependências só presentes no container. O container não traz pytest nem tests/: `docker compose cp backend/tests backend:/app/tests`, `pip install pytest` e `python -m pytest -c /dev/null --rootdir=/app` (PYTHONPATH=/app).
- Guarda de prompt-injection em nome/local (plano do handoff): não feita.

## Watch out
- O formato real da pergunta/resposta do Jev NÃO foi testado com chave; conferir ao receber TYPESAFE_API_KEY (no .env, nunca no chat).
- `trail check` acusou 20 conflitos (seções de numerologia) antes do commit; não analisados.
- 18 commits locais sem push.
