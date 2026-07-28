from fastapi.testclient import TestClient

from flowforge.database import Base, engine
from flowforge.main import app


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
