from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Response, status
from sqlalchemy.orm import Session

from .database import Base, engine, get_session
from .schemas import JobCreate, JobRead
from .services import submit_job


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

