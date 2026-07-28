# FlowForge

FlowForge is a small durable workflow-execution API. It accepts idempotent job
submissions, records state transitions, and is designed to execute work through
recoverable worker processes.

The project intentionally focuses on backend fundamentals that are difficult in
production: durable state, idempotency, retries, auditability, and recovery.

## MVP scope

- Submit a job using a client-provided idempotency key.
- Persist job and execution-attempt state in SQLite for local development.
- Run queued jobs with retry and backoff policies.
- Expose job status and a chronological event timeline.
- Ship integration tests, Docker Compose, and API documentation.

## Planned architecture

```text
Client -> FastAPI API -> SQLite/PostgreSQL job store
                         |
                         v
                    durable worker
                         |
                         v
                execution attempts + event log
```

## Local development

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m pip install --group dev
.venv/bin/uvicorn flowforge.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for interactive API documentation.

Submit a job:

```bash
curl -X POST http://127.0.0.1:8000/v1/jobs \
  -H 'content-type: application/json' \
  -d '{
    "task_type": "send_email",
    "payload": {"recipient": "user@example.com"},
    "idempotency_key": "demo-email-001",
    "max_attempts": 3
  }'
```

## Project roadmap

See [ROADMAP.md](ROADMAP.md) for the commit-sized implementation plan.

## Run with Docker

```bash
docker compose up --build api
```

In a second terminal, process one queued job:

```bash
docker compose run --rm worker
```

The Compose environment persists SQLite data in a named Docker volume. The
current SQLite implementation intentionally supports one worker at a time;
multi-worker operation is a planned PostgreSQL evolution.

## API lifecycle

1. `POST /v1/jobs` accepts a request with an idempotency key.
2. Repeating the same key returns the original job rather than creating another.
3. `python -m flowforge.worker --once` claims one queued job and records every
   state transition as an event.
4. `GET /v1/jobs/{job_id}` and `GET /v1/jobs/{job_id}/events` expose state and
   an audit timeline.
