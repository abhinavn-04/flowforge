from fastapi.testclient import TestClient

from flowforge.database import Base, engine
from flowforge.main import app
from flowforge.worker import execute_next_job
from flowforge.database import SessionLocal


def setup_function() -> None:
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_submit_job_returns_a_queued_job() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/v1/jobs",
            json={
                "task_type": "send_email",
                "payload": {"recipient": "user@example.com"},
                "idempotency_key": "email-42",
                "max_attempts": 3,
            },
        )

    assert response.status_code == 201
    assert response.json()["status"] == "queued"
    assert response.json()["attempts"] == 0


def test_repeated_idempotency_key_returns_the_original_job() -> None:
    payload = {
        "task_type": "send_email",
        "payload": {"recipient": "user@example.com"},
        "idempotency_key": "email-42",
        "max_attempts": 3,
    }

    with TestClient(app) as client:
        first = client.post("/v1/jobs", json=payload)
        second = client.post("/v1/jobs", json=payload)

    assert first.status_code == 201
    assert second.status_code == 200
    assert second.json()["id"] == first.json()["id"]


def test_worker_retries_then_succeeds_and_records_the_timeline() -> None:
    with TestClient(app) as client:
        created = client.post(
            "/v1/jobs",
            json={
                "task_type": "demo_failure",
                "payload": {"fail_until_attempt": 1},
                "idempotency_key": "retry-42",
                "max_attempts": 2,
            },
        ).json()

        with SessionLocal() as session:
            first_run = execute_next_job(session)
            first_status = first_run.status if first_run is not None else None
            second_run = execute_next_job(session)

        timeline = client.get(f"/v1/jobs/{created['id']}/events")

    assert first_status == "queued"
    assert second_run is not None and second_run.status == "succeeded"
    assert [event["event_type"] for event in timeline.json()] == [
        "job_queued",
        "execution_started",
        "retry_scheduled",
        "execution_started",
        "execution_succeeded",
    ]
