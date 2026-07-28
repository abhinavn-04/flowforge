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
