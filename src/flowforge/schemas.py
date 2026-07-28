from datetime import datetime

from pydantic import BaseModel, Field

from .models import JobStatus


class JobCreate(BaseModel):
    task_type: str = Field(min_length=1, max_length=100, examples=["send_email"])
    payload: dict = Field(default_factory=dict)
    idempotency_key: str = Field(min_length=1, max_length=128, examples=["invoice-1042-email"])
    max_attempts: int = Field(default=3, ge=1, le=10)


class JobRead(BaseModel):
    id: str
    task_type: str
    status: JobStatus
    attempts: int
    max_attempts: int
    result: dict | None
    created_at: datetime | None

    model_config = {"from_attributes": True}


class JobEventRead(BaseModel):
    event_type: str
    detail: str
    created_at: datetime | None

    model_config = {"from_attributes": True}
