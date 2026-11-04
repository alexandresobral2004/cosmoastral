---
title: "Jev ja integrado; ativar significa checar, nao configurar"
author: Francisco
date: 2026-11-04
branch: main
cost: { minutes: 2, tokens: 39120 }
touches:
  - backend/Dockerfile
  - backend/app/services/rag_service_fastembed.py
  - backend/rag_index_fastembed/documents.json
  - backend/rag_index_fastembed/embeddings.npy
  - backend/rag_index_fastembed/metadata.json
  - backend/requirements-prod.txt
  - backend/app/services/rag_index_bucket.py
  - backend/rag_index_fastembed/.keep
  - backend/tests/unit/test_rag_index_bucket.py
  - backend/app/services/jev_service.py
---

## Decided
- Jev (TypeSafe) is already wired in the backend: `backend/app/services/jev_service.py` is the service, and `TYPESAFE_API_KEY` is set in `.env` (never in chat or in committed files).
- A request to "ativar o Jev" needs no new setup. The next step is a health check of `jev_service.py`, which costs API credits, so it needs the user's go-ahead.

## Tried and ruled out
- Searching the TypeSafe plugin skill for an activation step: the skill (`typesafe:typesafe-ai`) only holds design and docs guidance. It does not activate anything.

## Watch out
- Do not print the value of `TYPESAFE_API_KEY` when checking config; grep for the key name only.
- If Jev seems inactive, check the key and service health before changing code.
