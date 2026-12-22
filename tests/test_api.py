import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Use an isolated SQLite database for tests.
os.environ["DATABASE_URL"] = "sqlite:///./test_evaluations.db"
from app.main import app
from app.database import Base, engine

client = TestClient(app)

def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

def sample_payload():
    return {
        "category": "  General ",
        "prompt": "Return only the word blue.",
        "response": "blue",
        "instruction_following": 5,
        "accuracy": 5,
        "relevance": 5,
        "clarity": 5,
        "rationale": "It follows the exact-output instruction."
    }

def test_health():
    assert client.get("/health").json()["status"] == "ok"

def test_create_and_read_evaluation():
    created = client.post("/evaluations", json=sample_payload())
    assert created.status_code == 201
    body = created.json()
    assert body["category"] == "general"
    assert body["overall_score"] == 5.0
    fetched = client.get(f"/evaluations/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == body["id"]

def test_reject_out_of_range_score():
    payload = sample_payload()
    payload["accuracy"] = 6
    assert client.post("/evaluations", json=payload).status_code == 422

def test_metrics():
    client.post("/evaluations", json=sample_payload())
    data = client.get("/metrics").json()
    assert data["total_evaluations"] == 1
    assert data["overall_average"] == 5.0
    assert data["dimension_averages"]["accuracy"] == 5.0

def test_delete():
    created = client.post("/evaluations", json=sample_payload()).json()
    assert client.delete(f"/evaluations/{created['id']}").status_code == 204
    assert client.get(f"/evaluations/{created['id']}").status_code == 404
