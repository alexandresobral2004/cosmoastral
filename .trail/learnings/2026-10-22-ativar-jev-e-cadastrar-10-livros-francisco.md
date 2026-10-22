---
title: Ativar Jev e cadastrar 10 livros novos no RAG
author: Francisco
date: 2026-10-22
branch: main
cost: { minutes: 4, tokens: 82992 }
touches:
  - backend/scripts/add_book_to_index.py
---

## Decided
"Rede neural treinada com os livros" = o próprio RAG: fastembed já gera embeddings (modelo neural pré-treinado) do texto dos PDFs; não existe nem é necessário treinar um modelo do zero para isso.
Cadastro de PDFs novos usa o script já existente backend/scripts/add_book_to_index.py (incremental, um livro por vez, não destrói o resto do índice). Delegado a um subagente por causa do volume (10 PDFs em docs/livros/): extrair autor/título reais da folha de rosto de cada PDF (nome de arquivo às vezes truncado ou errado) e tentar calibrar --deslocamento comparando página impressa vs posição real no PDF.
Jev (TypeSafe): TYPESAFE_API_KEY já existe no .env da raiz (lido pelo docker-compose do serviço backend); ativação local só depende do container subir com esse .env. Produção (Railway) ainda não confirmada nesta sessão — nenhum projeto Railway linkado (`railway status` pediu `railway link`).

## Tried and ruled out
Não foi considerado treinar uma rede neural própria com os livros: não há pipeline de treino no repo e não faria sentido para 10 PDFs: a rota certa é indexação RAG (embeddings), não fine-tuning.

## Watch out
Repo que era PÚBLICO (learning de 18/10) agora está PRIVATE (confirmado com `gh repo view --json visibility`) — ainda assim, nunca commitar o índice (backend/rag_index_fastembed/*) sem o usuário pedir explicitamente; são arquivos já versionados no git, então um git status mostra a diferença antes de qualquer commit.
Gerar embeddings em lote grande estoura memória do container (saída 137) — add_book_to_index.py já faz lotes de 50 com batch_size=8, não precisa mudar.
Alguns PDFs novos podem ser escaneados (sem texto extraível) ou ter nome de arquivo com autor truncado/errado — checar a folha de rosto do próprio PDF antes de assumir o --fonte pelo nome do arquivo.
