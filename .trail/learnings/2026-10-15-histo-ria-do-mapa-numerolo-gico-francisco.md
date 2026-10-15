---
title: "História do mapa numerológico em partes, por demanda e salva no banco"
author: Francisco
date: 2026-10-15
branch: main
cost: { minutes: 23, tokens: 121791 }
touches:
  - "__tests__/components/numerology-report.test.tsx"
  - src/components/numerology-report.tsx
  - src/components/numerology/story.tsx
  - src/services/api/numerology-api.ts
  - src/services/api/types.ts
  - backend/app/api/interpretation/numerology.py
  - backend/app/models/database.py
  - backend/app/services/numerology_ai.py
  - backend/tests/unit/test_numerology_ai.py
  - src/components/numerology/ai-interpretation.tsx
---

## Decided
- Substituiu a "Interpretação da numeróloga (IA)" única por 5 partes (retrato, passado, presente, futuro, fio), cada uma com a sua tarefa (numerology_ai.PARTS) e só as fontes da sua fase. Escritas em ordem; cada uma recebe o texto das anteriores ("JÁ ESCRITO") sem as citações entre parênteses, para não repetir.
- Persistência: tabela numerology_parts (user_id, part, input_hash, texto, dados JSON). `input_hash` = hash das fontes (por texto, não por id F#) + dados da parte; o fecho depende dos hashes das anteriores. Atualização incremental: só reescreve parte ausente ou com hash diferente. GET/POST /api/numerology/report/story (POST gera, rate limit de LLM).
- Retrato não leva idade nem linhas "do sistema" nos dados: elas falam de "agora" e invalidariam o texto todo ano.
- Tela: botão por demanda (story.tsx); cada parte aparece depois da seção `secao` do relatório; sem seção conhecida vai para o fim.

## Tried and ruled out
- Ids F# globais no hash: mudam quando outra seção ganha fonte, então o retrato era reescrito sem necessidade; por isso `chave` (sha1 do texto) em hash e em `fontes_chaves`.
- Passar ao fecho o texto anterior com "(Machado, p. 47)": a IA copiou esse formato e esqueceu os marcadores [F#], e a validação descartou tudo. O prompt do fecho agora exige marcadores e as citações saem do "já escrito".

## Watch out
- O container do backend recebe o código por `docker compose cp` (imagem não reconstruída); reconstruir a imagem antes de dar o deploy como definitivo. Porta do backend no container está em 8000, não 8010.
- Testes: pytest só roda no container (instalar pytest; `-c /dev/null --rootdir=/app`). Falhas de test_auth_login no container (NoResultFound) não foram investigadas.
- Jev ainda sem chave: conferência real nunca testada. 24 commits locais sem push.
