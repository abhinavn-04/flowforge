# FlowForge implementation plan

Each milestone maps to a small, reviewable commit. The goal is a finished,
portfolio-ready MVP quickly, not an endless platform.

| Milestone | Deliverable | Planned commit message |
| --- | --- | --- |
| 1 | Repository, scope, and architecture | `chore: initialize FlowForge project` |
| 2 | FastAPI app, database models, idempotent job submission | `feat: add idempotent job submission API` |
| 3 | Worker loop, attempts, retries, and state transitions | `feat: execute queued jobs with retry policy` |
| 4 | Job event timeline and health endpoints | `feat: expose job timeline and health checks` |
| 5 | Integration tests and developer tooling | `test: cover job submission and retry flows` |
| 6 | Docker, CI, screenshots, and release-quality README | `docs: prepare portfolio-ready project` |

Milestones 1-6 are now implemented. The next optional iteration is replacing
SQLite with PostgreSQL and adding multi-worker row locking; it is deliberately
not required for the portfolio MVP.

## Definition of done

- A new contributor can start the API with documented commands.
- Repeating a submission with the same idempotency key never creates a second job.
- A failed execution is retried only up to its declared limit.
- Every state change appears in the job's event timeline.
- Tests cover the happy path, duplicate submission, and retry exhaustion.
- The repository has no secrets and can be linked from a resume.
