---
title: "Bucket do indice RAG: checagem de atualizacao por ETag, nao so tamanho"
author: Francisco
date: 2026-11-04
branch: main
cost: { minutes: 3, tokens: 35730 }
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
---

## Decided
- `backend/app/services/rag_index_bucket.py` now re-downloads a file when its ETag in the bucket differs from the ETag saved locally (`.bucket_etags.json`), even when the size is the same.
- The marker is written last, after the swap. A crash before that makes the next run download again, which is safe.

## Tried and ruled out
- Size-only comparison: an index rebuilt with same-size files stayed stale in production without any error.

## Watch out
- The three `os.replace` calls are not atomic together; a reader in that window can see a mixed index. Not fixed yet.
- Test `test_troca_e_atomica_se_um_download_falha` only covers a failed download, not the swap window.
- Run unit tests with `.venv/bin/python -m pytest ... -o addopts=""`; the system Python lacks the app dependencies.
