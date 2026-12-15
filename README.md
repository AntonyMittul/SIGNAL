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

The ingestion command requests English-language coverage, validates article URLs, removes common tracking parameters, keeps GDELT's `seendate` as `discovered_at`, assigns a category, and skips duplicate normalized URLs. GDELT does not require an API key.

The API also starts a background refresh on startup and repeats it every three hours. Configure `INGESTION_INTERVAL_HOURS` or set `INGESTION_ON_STARTUP=false` if needed.

PostgreSQL can be used later by changing `DATABASE_URL`; the SQLAlchemy and Alembic layers remain portable.

## Article enrichment

Apply the content-acquisition migration:

```bash
alembic upgrade head
```

Run the enrichment worker manually. It respects publisher `robots.txt`, extracts readable article text where available, and records unavailable or restricted content without fabricating a summary:

```bash
python -m app.enrich --limit 10
```

To enable Gemini summaries, add your own key to `backend/.env`:

```env
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
```

The key stays server-side and is never exposed to the frontend. Without a key, content acquisition still runs and summaries remain pending.
