FROM python:3.11-slim as builder

WORKDIR /app

# Install build dependencies (including swig for pyswisseph/kerykeion)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gcc \
    g++ \
    swig \
    libc6-dev \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip first
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Dependências vêm do requirements-prod.txt (fonte única): o que entrar lá chega à imagem.
# O fastembed (RAG) é pesado e vai num passo à parte, com timeout maior.
COPY requirements-prod.txt requirements.txt
RUN grep -v -i '^fastembed' requirements.txt > requirements-base.txt \
    && grep -i '^fastembed' requirements.txt > requirements-rag.txt

RUN pip install --no-cache-dir --user --timeout=180 --retries=3 -r requirements-base.txt

RUN pip install --no-cache-dir --user --timeout=600 --retries=3 -r requirements-rag.txt

# Final stage
FROM python:3.11-slim

WORKDIR /app

# Runtime dependencies only (libpq5 for PostgreSQL, libc6 for compiled extensions)
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    libc6 \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH=/root/.local/bin:$PATH \
    PORT=8000

# Copy installed packages
COPY --from=builder /root/.local /root/.local

# Copy application
COPY app/ ./app/

# Prompt mestre lido em tempo de execução (sem ele cai num prompt simplificado)
COPY docs/PROMPT_MASTER_LITERAL_PT.txt ./docs/PROMPT_MASTER_LITERAL_PT.txt

# Índice do RAG (embeddings + documentos); sem ele toda interpretação cai em "base indisponível".
# Localmente o docker-compose monta como volume, mas em produção precisa estar na imagem.
COPY rag_index_fastembed/ ./rag_index_fastembed/

# Sínteses da numerologia (relatório numerológico lê estes JSON em tempo de execução)
COPY docs/numerologia/ ./docs/numerologia/

# Copy migrations directory (for manual migrations if needed)
# Note: This will fail if migrations/ doesn't exist, but that's OK for production
# The migrations are handled automatically by the app on startup
COPY migrations/ ./migrations/

# Health check DESABILITADO temporariamente para debug
# Railway pode estar parando o container se o health check falhar
# Descomente após confirmar que o servidor está rodando corretamente
# HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
#     CMD sh -c 'PORT=${PORT:-8000}; python3 -c "import urllib.request, json, os; port = os.environ.get(\"PORT\", \"8000\"); r = urllib.request.urlopen(f\"http://localhost:{port}/health\", timeout=5); data = json.loads(r.read()); exit(0 if data.get(\"status\") == \"healthy\" else 1)"'

# Use PORT environment variable (defaults to 8000 if not set)
# Railway e outras plataformas definem PORT automaticamente
CMD sh -c 'uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --loop asyncio'
