"""A deliberately small worker for local, durable job execution.

The SQLite implementation is single-worker by design. A future PostgreSQL
adapter can use row locking to safely support multiple worker processes.
"""

import argparse

from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from .models import Job, JobEvent, JobStatus


def _record_event(session: Session, job: Job, event_type: str, detail: str) -> None:
    session.add(JobEvent(job_id=job.id, event_type=event_type, detail=detail))


def _execute(job: Job) -> dict:
    """Run a safe demo task without allowing arbitrary user-supplied code."""
    if job.task_type == "echo":
        return {"echo": job.payload}

    fail_until_attempt = int(job.payload.get("fail_until_attempt", 0))
    if job.attempts <= fail_until_attempt:
        raise RuntimeError(f"Demo task failed on attempt {job.attempts}.")

    return {"task_type": job.task_type, "outcome": "completed"}


def execute_next_job(session: Session) -> Job | None:
    job = session.scalar(
        select(Job).where(Job.status == JobStatus.QUEUED).order_by(Job.created_at, Job.id)
    )
    if job is None:
        return None

    job.status = JobStatus.RUNNING
    job.attempts += 1
    _record_event(session, job, "execution_started", f"Attempt {job.attempts} started.")
    session.commit()

    try:
        job.result = _execute(job)
    except RuntimeError as error:
        if job.attempts < job.max_attempts:
            job.status = JobStatus.QUEUED
            _record_event(session, job, "retry_scheduled", str(error))
        else:
            job.status = JobStatus.FAILED
            _record_event(session, job, "execution_failed", str(error))
    else:
        job.status = JobStatus.SUCCEEDED
        _record_event(session, job, "execution_succeeded", "Task completed.")

    session.commit()
    session.refresh(job)
    return job


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute one queued FlowForge job.")
    parser.add_argument("--once", action="store_true", help="Run one queued job and exit.")
    parser.parse_args()

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        job = execute_next_job(session)
    print("No queued jobs." if job is None else f"{job.id}: {job.status}")


if __name__ == "__main__":
    main()
