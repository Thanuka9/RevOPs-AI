import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

from app.main import app

client = TestClient(app)

def test_predict_endpoint():
    response = client.post(
        "/api/predict",
        json={"billed_amount": 1000.0, "claim_complexity": 2}
    )
    assert response.status_code == 200
    data = response.json()
    assert "predicted_days_to_payment" in data
    assert data["predicted_days_to_payment"] > 0
    assert "message" in data

def test_audit_run_endpoint():
    # Since DB is empty, it should process 0 records safely
    response = client.post("/api/audit/run")
    assert response.status_code == 200
    assert "Audit complete" in response.json()["message"]

@patch('app.api.ingestion.fetch_board_data', new_callable=AsyncMock)
def test_monday_ingestion_endpoint(mock_fetch):
    mock_fetch.return_value = [
        {"patient_id": "John Doe", "service_date": "2023-10-01", "billed_amount": 150.0, "status": "Pending"}
    ]
    response = client.post("/api/ingest/monday/123456")
    assert response.status_code == 200
    assert "Successfully ingested" in response.json()["message"]
