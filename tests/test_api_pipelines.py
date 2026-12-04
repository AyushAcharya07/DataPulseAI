from unittest.mock import patch
from uuid import uuid4

from fastapi.testclient import TestClient

from datapulse.api.main import app

client = TestClient(app)


@patch("datapulse.api.routes.pipelines.get_all_pipelines")
def test_list_pipelines(mock_get_all_pipelines):
    """Test successful retrieval of registered pipelines."""

    mock_get_all_pipelines.return_value = [
        {
            "id": 1,
            "pipeline_id": "44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de",
            "pipeline_name": "Customer ETL",
            "description": "Customer data processing",
            "status": "ACTIVE",
            "configuration": {"input_format": "csv"},
            "created_at": "2026-12-04T10:00:00+00:00",
            "updated_at": "2026-12-04T10:00:00+00:00",
        }
    ]

    response = client.get("/api/v1/pipelines/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["pipeline_name"] == "Customer ETL"

    mock_get_all_pipelines.assert_called_once()


@patch("datapulse.api.routes.pipelines.get_all_pipelines")
def test_list_pipelines_empty(mock_get_all_pipelines):
    """Test listing pipelines when none are registered."""

    mock_get_all_pipelines.return_value = []

    response = client.get("/api/v1/pipelines/")

    assert response.status_code == 200
    assert response.json() == []


@patch("datapulse.api.routes.pipelines.get_pipeline_by_id")
@patch("datapulse.api.routes.pipelines.register_pipeline_with_files")
def test_register_pipeline(
    mock_register_pipeline,
    mock_get_pipeline_by_id,
):
    """Test successful pipeline registration."""

    pipeline_id = uuid4()

    mock_register_pipeline.return_value = {
        "id": 1,
        "pipeline_id": pipeline_id,
    }

    mock_get_pipeline_by_id.return_value = {
        "id": 1,
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "description": "Customer data processing",
        "status": "ACTIVE",
        "configuration": {"input_format": "csv"},
        "created_at": "2026-12-04T10:00:00+00:00",
        "updated_at": "2026-12-04T10:00:00+00:00",
    }

    response = client.post(
        "/api/v1/pipelines/",
        data={
            "pipeline_name": "Customer ETL",
            "description": "Customer data processing",
            "configuration": '{"input_format": "csv"}',
        },
        files={
            "script": (
                "customer_pipeline.py",
                b"print('Hello DataPulse')",
                "text/x-python",
            )
        },
    )

    assert response.status_code == 201
    assert response.json()["pipeline_name"] == "Customer ETL"
    assert response.json()["configuration"] == {"input_format": "csv"}

    mock_register_pipeline.assert_called_once()
    mock_get_pipeline_by_id.assert_called_once_with(pipeline_id)


def test_register_pipeline_missing_script():
    """Test registration without the required Python script."""

    response = client.post(
        "/api/v1/pipelines/",
        data={"pipeline_name": "Customer ETL"},
    )

    assert response.status_code == 422


def test_register_pipeline_invalid_script_extension():
    """Test registration with an invalid script extension."""

    response = client.post(
        "/api/v1/pipelines/",
        data={"pipeline_name": "Customer ETL"},
        files={
            "script": (
                "customer_pipeline.txt",
                b"print('Hello')",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == ("Pipeline script must have a .py extension.")


def test_register_pipeline_invalid_configuration():
    """Test registration with invalid JSON configuration."""

    response = client.post(
        "/api/v1/pipelines/",
        data={
            "pipeline_name": "Customer ETL",
            "configuration": "{invalid json}",
        },
        files={
            "script": (
                "customer_pipeline.py",
                b"print('Hello')",
                "text/x-python",
            )
        },
    )

    assert response.status_code == 400


def test_register_pipeline_configuration_not_object():
    """Test registration when configuration is valid JSON but not an object."""

    response = client.post(
        "/api/v1/pipelines/",
        data={
            "pipeline_name": "Customer ETL",
            "configuration": '["csv"]',
        },
        files={
            "script": (
                "customer_pipeline.py",
                b"print('Hello')",
                "text/x-python",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Configuration must be a JSON object."


def test_register_pipeline_invalid_requirements_filename():
    """Test registration with an invalid dependency filename."""

    response = client.post(
        "/api/v1/pipelines/",
        data={"pipeline_name": "Customer ETL"},
        files=[
            (
                "script",
                (
                    "customer_pipeline.py",
                    b"print('Hello')",
                    "text/x-python",
                ),
            ),
            (
                "requirements",
                (
                    "dependencies.txt",
                    b"pandas",
                    "text/plain",
                ),
            ),
        ],
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Dependency file must be named requirements.txt."
    )
