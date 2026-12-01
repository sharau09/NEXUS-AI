from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert "NEXUS AI" in response.json()["message"]


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_summary_handles_empty_dataset(monkeypatch):
    import pandas as pd
    import api.main as api_module

    monkeypatch.setattr(api_module, "load_results", lambda name: pd.DataFrame({"anomaly": []}))
    response = client.get("/summary")
    assert response.status_code == 200
    assert response.json()["total_records"] == 0
    assert response.json()["anomaly_percentage"] == 0.0


def test_metrics_limit_is_validated():
    response = client.get("/metrics?limit=0")
    assert response.status_code == 422


def test_health_reports_missing_files(monkeypatch):
    import api.main as api_module

    monkeypatch.setattr(api_module, "PROCESSED_DIR", __import__("pathlib").Path("/definitely/missing"))
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "degraded"
    assert len(response.json()["missing_analysis_files"]) == 3
