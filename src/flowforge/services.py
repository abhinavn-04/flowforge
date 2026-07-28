from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Job, JobEvent
from .schemas import JobCreate


def submit_job(session: Session, request: JobCreate) -> tuple[Job, bool]:
    """Create a queued job, or return the prior job for the same client key."""
    existing = session.scalar(
        select(Job).where(Job.idempotency_key == request.idempotency_key)
    )
    if existing is not None:
        return existing, False

    job = Job(
        task_type=request.task_type,
        payload=request.payload,
        idempotency_key=request.idempotency_key,
        max_attempts=request.max_attempts,
    )
    session.add(job)
    session.flush()
    session.add(
        JobEvent(
            job_id=job.id,
            event_type="job_queued",
            detail="Job accepted for execution.",
        )
    )
    session.commit()
    session.refresh(job)
    return job, True

