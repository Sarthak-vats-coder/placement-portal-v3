# Placement Portal V3

A campus recruitment application built with Flask and Vue 3. Companies publish jobs, administrators review them, and students apply and track interview decisions.

[Deployment guide](DEPLOYMENT.md) · [Data models](backend/models.py) · [Integration tests](backend/tests/test_demo.py) · [CI runs](../../actions/workflows/backend-tests.yml)

## Try the three roles

With Git and Docker Compose installed, clone the repository and copy the environment template.

```sh
git clone https://github.com/Sarthak-vats-coder/placement-portal-v3.git
cd placement-portal-v3
cp .env.example .env
```

In PowerShell, use `Copy-Item .env.example .env`. Set distinct values for `SECRET_KEY`, `JWT_SECRET_KEY` and `POSTGRES_PASSWORD` in the local file. Run `python -c "import secrets; print(secrets.token_hex(32))"` once per value. Keep demo-only mode enabled.

```sh
docker compose up --build -d
docker compose ps
```

Open [the local portal](http://127.0.0.1:8088). Use fictional records only.

| Role | What to try |
| --- | --- |
| Student | Apply for a job, check the dashboard and export the application history. |
| Company | Review applicants, shortlist a student and schedule an interview. |
| Administrator | Review company registrations and job posts, then inspect placement statistics. |

Open a separate private browser session to compare workspaces. Each visitor gets an isolated dataset. Resetting a workspace invalidates its old access token and export links.

## Architecture

```mermaid
flowchart TD
  UI[Vue client] -->|HTTP via /api| API[Flask REST API]
  API -->|Demo session| Lite[SQLite per visitor]
  API -->|Main database| PG[PostgreSQL]
  API -->|Cache and counters| Redis[Redis]
  API -. Optional jobs .-> Redis
  Beat[Celery Beat] --> Redis
  Redis --> Worker[Celery worker]
  Worker --> Mail[Mailpit]
```

[Compose](compose.yaml) starts the frontend, API, PostgreSQL and Redis. [Demo routing](backend/demo.py) isolates visitor changes in separate SQLite files. This lets reviewers try the same seeded workflow independently.

The demo generates CSV downloads immediately and sends no email. For non-demo development, `docker compose --profile background up -d` adds the worker, scheduler and Mailpit. Background jobs include interview reminders, monthly reports and CSV exports.

## Recruitment data model

```mermaid
erDiagram
  USER ||--o| STUDENT : identifies
  USER ||--o| COMPANY : identifies
  COMPANY ||--o{ JOB_POST : publishes
  STUDENT ||--o{ APPLICATION : submits
  JOB_POST ||--o{ APPLICATION : receives
  APPLICATION ||--o| PLACEMENT : produces
  COMPANY ||--o{ PLACEMENT : offers
  STUDENT ||--o{ PLACEMENT : receives
  JOB_POST ||--o{ PLACEMENT : fills
```

An application links a student to a job post. The unique application reference on a placement prevents two placement records for the same application.

## API walkthrough

Paths below are relative to Flask. The Compose frontend adds the `/api` prefix. Use the returned access token as `Authorization: Bearer <access_token>` for protected requests.

| Method | Path | Behaviour |
| --- | --- | --- |
| GET | `/health` | Check API availability. |
| POST | `/demo/login` | Send `{"role":"STUDENT"}`. Other role values are `COMPANY` and `ADMIN`. |
| GET | `/student/dashboard` | View the current student's application summary. |
| POST | `/student/job/5/apply` | Apply to a seeded job. A duplicate returns HTTP 400. |
| GET | `/company/dashboard` | View the recruiter's dashboard with a company token. |
| GET | `/admin/dashboard` | View aggregate statistics with an administrator token. |
| POST | `/demo/reset` | Send the role and existing `session` to replace the workspace. |

To switch roles in the same workspace, pass the previous response's `demo_session` as `session` in the next login request.

## Test the backend

From the repository root, use an activated Python virtual environment. CI targets Python 3.12.

```sh
cd backend
python -m pip install -r requirement.txt
python -m unittest discover -s tests -v
```

The suite uses temporary SQLite files and an in-memory cache substitute. It checks seeded role access, duplicate applications, visitor isolation, cache ownership, token revocation, invalid requests and capacity limits. It does not exercise a live PostgreSQL, Redis or SMTP server.

## Project context

Developed as an academic placement management project.
