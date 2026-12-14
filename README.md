# SIGNAL

SIGNAL is a technology and AI news intelligence platform. The repository contains the Figma-exported React/Vite frontend and a FastAPI backend with SQLite storage for local development.

## Current phase

Phase 2 establishes the GDELT provider, URL normalization, deduplication, categorization, database migration, and ingestion CLI. Frontend API integration and AI enrichment are follow-up phases.

## Frontend

```bash
pnpm install
pnpm dev
```

## Backend

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy ..\\.env.example .env
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

The local backend uses SQLite, so no PostgreSQL server, user, or password is required. The database is created as `backend/signal.db`. API documentation is available at `http://localhost:8000/docs` once the server is running.

## GDELT ingestion

From the `backend` directory:

```bash
python -m app.cli
```

The ingestion command uses one combined GDELT query, validates article URLs, removes common tracking parameters, keeps GDELT's `seendate` as `discovered_at`, assigns a category, and skips duplicate normalized URLs. GDELT does not require an API key.

PostgreSQL can be used later by changing `DATABASE_URL`; the SQLAlchemy and Alembic layers remain portable.
