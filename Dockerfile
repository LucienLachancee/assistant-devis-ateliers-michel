FROM ghcr.io/astral-sh/uv:python3.11-bookworm-slim

WORKDIR /projet

# Les dépendances d'abord : cette couche reste en cache quand seul le code change.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

COPY app app
COPY loader loader
COPY cypher cypher
COPY sql sql
COPY static static

ENV PATH="/projet/.venv/bin:$PATH" PYTHONUNBUFFERED=1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
