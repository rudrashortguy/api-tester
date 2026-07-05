from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)


def test_run_test():
    resp = client.post("/api/test", json={
        "url": "https://httpbin.org/get",
        "method": "GET",
        "concurrency": 5,
    })
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_requests"] == 5
    assert data["min"] >= 0
    assert data["max"] >= data["min"]
    assert data["avg"] >= 0
    assert data["p95"] >= 0
    assert len(data["histogram"]) > 0
    assert data["errors"] >= 0
