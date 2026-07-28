from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy.orm import Session

from .database import Base, engine, get_session
from .schemas import JobCreate, JobEventRead, JobRead
from .services import get_job, get_job_events, submit_job


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="FlowForge",
    version="0.1.0",
    description="A durable workflow execution API.",
    lifespan=lifespan,
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/v1/jobs", response_model=JobRead, status_code=status.HTTP_201_CREATED)
def create_job(
    request: JobCreate,
    response: Response,
    session: Session = Depends(get_session),
) -> JobRead:
    job, created = submit_job(session, request)
    if not created:
        response.status_code = status.HTTP_200_OK
    return JobRead.model_validate(job)


@app.get("/v1/jobs/{job_id}", response_model=JobRead)
def read_job(job_id: str, session: Session = Depends(get_session)) -> JobRead:
    job = get_job(session, job_id)
    if job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return JobRead.model_validate(job)


@app.get("/v1/jobs/{job_id}/events", response_model=list[JobEventRead])
def read_job_events(
    job_id: str, session: Session = Depends(get_session)
) -> list[JobEventRead]:
    if get_job(session, job_id) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found")
    return [JobEventRead.model_validate(event) for event in get_job_events(session, job_id)]
