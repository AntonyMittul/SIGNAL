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

The API also starts a background refresh on startup and repeats it every three hours. Each refresh automatically runs the enrichment worker for pending stories, so new feeds receive summaries without a separate command. Configure `INGESTION_INTERVAL_HOURS` or set `INGESTION_ON_STARTUP=false` if needed.

## Authentication

Authentication uses the SQLite database for users and per-user saved stories. Run `alembic upgrade head` after pulling the project, then set `AUTH_SECRET` to a long random value and `GOOGLE_CLIENT_ID` to the same web client ID used by the frontend. Set `VITE_GOOGLE_CLIENT_ID` in the frontend environment. Passwords are hashed on the server and Google credentials are verified server-side before a session is issued.

## Deployment

The repository includes `vercel.json` for the Vite frontend and `render.yaml` for the API, Render Postgres database, and three-hour refresh cron job. Create the Render Blueprint first, then set `FRONTEND_ORIGIN` to the deployed Vercel URL and configure `GOOGLE_CLIENT_ID` and `GEMINI_API_KEY` in Render. In Vercel, set `VITE_API_BASE_URL` to the Render API URL plus `/api` and set `VITE_GOOGLE_CLIENT_ID` to the Google web client ID. Add the Vercel production origin to Google’s Authorized JavaScript origins.

PostgreSQL can be used later by changing `DATABASE_URL`; the SQLAlchemy and Alembic layers remain portable.

## Article enrichment

Apply the content-acquisition migration:

```bash
alembic upgrade head
```

Run the enrichment worker manually when you want to process a larger backlog. It respects publisher `robots.txt`, extracts readable article text where available, and uses a clearly labeled metadata fallback when a publisher blocks retrieval or Gemini is temporarily unavailable:

```bash
python -m app.enrich --limit 10
```

To enable Gemini summaries, add your own key to `backend/.env`:

```env
GEMINI_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-2.5-flash
```

The key stays server-side and is never exposed to the frontend. Without a key, content acquisition still runs and summaries remain pending.
