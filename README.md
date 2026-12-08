# SIGNAL

SIGNAL is a technology and AI news intelligence platform. The repository currently contains the Figma-exported React/Vite frontend and the first backend foundation for the FastAPI/PostgreSQL implementation.

## Current phase

Phase 1 establishes the backend application boundary, configuration, database models, and `/health` endpoint. GDELT ingestion, migrations, article processing, and frontend API integration are intentionally separate follow-up phases.

## Frontend

```bash
pnpm install
pnpm dev
```

## Backend foundation

```bash
cd backend
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy ..\\.env.example .env
uvicorn app.main:app --reload --port 8000
```

The backend expects PostgreSQL at the `DATABASE_URL` in `.env`. No GDELT API key is required. API documentation is available at `http://localhost:8000/docs` once the server is running.

If Alembic reports `password authentication failed for user "signal"`, PostgreSQL is running but the credentials in `backend/.env` do not match a local PostgreSQL role. Connect through pgAdmin or `psql` as an administrator and run:

```sql
CREATE USER signal WITH PASSWORD 'choose-a-password';
CREATE DATABASE signal OWNER signal;
```

If the role already exists, reset it instead:

```sql
ALTER USER signal WITH PASSWORD 'choose-a-password';
```

Then set the same password in `backend/.env`:

```env
DATABASE_URL=postgresql+psycopg://signal:choose-a-password@localhost:5432/signal
```

Run `alembic upgrade head` again from the `backend` directory. If the password contains URL-reserved characters such as `@`, `:` or `/`, URL-encode them in `DATABASE_URL`.

## Phase 2: GDELT ingestion

From the `backend` directory, create the PostgreSQL schema and fetch real articles:

```bash
alembic upgrade head
python -m app.cli
```

The ingestion command uses one combined GDELT query, validates article URLs, removes common tracking parameters, keeps GDELT's `seendate` as `discovered_at`, assigns a category, and skips duplicate normalized URLs. GDELT does not require an API key.
