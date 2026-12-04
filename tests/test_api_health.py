from fastapi.testclient import TestClient

from datapulse.api.main import app

client = TestClient(app)


def test_health_check():
    """Test the DataPulse API health endpoint."""

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "application": "DataPulse AI",
    }
