# Portfolio live preview

Placement Portal V3 is a Vue recruitment workspace with a Flask API, three roles, Redis caching and optional Celery background services. The public preview should use `DEMO_ONLY=1` and contains synthetic data, isolated by visitor. A public URL requires a host and HTTPS.

## Local production-shaped preview

1. Make a copy of `.env.example` as `.env` and generate three different strong random secrets. Use hexadecimal values for safe PostgreSQL URL interpolation.
2. Run `docker compose up --build -d` from the project root.
3. Open http://127.0.0.1:8088. The production frontend serves the API under `/api/` on the same origin.
4. Check `docker compose ps` and `docker compose logs api frontend` if startup fails.

The `background` Compose profile adds Celery worker, scheduler and local Mailpit for non-demo development. The portfolio demo generates downloadable CSVs immediately and uses fictional records, without outgoing email.

## Host publicly

Deploy the Compose project to a Linux VM or container host supporting local persistent volumes. Keep the app bound to loopback and route HTTPS through a reverse proxy on the host. Set `PUBLIC_URL` to the public HTTPS origin, and use unique secrets and a persistent volume. Keep `DEMO_ONLY=1`. The demo SQLite workspaces require a shared local filesystem supporting SQLite locking, so start with one API service instance. The main relational application database uses PostgreSQL. Do not expose Redis or PostgreSQL directly to the internet.

Example proxy configuration (Caddy on the same server):

```caddy
placement.example.com {
    reverse_proxy 127.0.0.1:8088
}
```

Replace the example hostname with your own DNS name. The public preview URL is the HTTPS origin you configure. Set `NEXT_PUBLIC_PLACEMENT_PREVIEW_URL` in the portfolio deployment environment and rebuild the static Next.js site. The existing visual and terminal project lists already render the configured URL as a Live Preview link. In portfolio development mode, the link defaults to `http://127.0.0.1:8088`.

## Local developer workflow

Run Redis, then install `backend/requirement.txt` into a virtual environment. Run `python -m flask --app app run --host 127.0.0.1` from `backend`, and `npm ci && npm run dev` from `frontend`. Set `ADMIN_EMAIL` and `ADMIN_PASSWORD` locally only if you need a regular administrator account; demo mode needs no credentials.

## Architecture

- Vue 3 frontend, single-origin API routing in production.
- Flask REST resources, JWT, server-enforced role and ownership checks.
- SQLAlchemy and PostgreSQL for persistent application records; isolated SQLite workspaces for demo sessions.
- Redis for cached data and background task transport. Private files are stored outside public static assets.
- Optional Celery worker and beat for real application reports and interview reminders.

The demo is designed for portfolio visitors to explore all roles, switch roles within their session, reset their sample data, and test workflows. Demo sessions expire; no visitor should enter real personal information in sample records.

## Database migrations

The API container runs `alembic upgrade head` automatically before Gunicorn starts. The baseline migration creates all six application tables and the unique application index. For an existing database created by the pre-migration app, verify its schema and back up its data before stamping the baseline with `alembic stamp 0001`; then use `alembic upgrade head`. On a fresh deployment no manual stamp is required. Generate future revisions from `backend` with `alembic revision --autogenerate -m "description"`, review them and run `alembic upgrade head`.

## Verification

- `cd backend` and `python -m unittest discover -s tests -v` verifies six backend integration scenarios.
- `cd frontend` and `npm run build` verifies the Vue production bundle. `npm audit` checks the dependency lockfile.
- `docker compose ps` and `GET /api/health` verify the production-shaped stack.
- Open the preview, choose each role, browse its populated dashboard, switch roles and reset the workspace.
