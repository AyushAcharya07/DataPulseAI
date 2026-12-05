from unittest.mock import patch
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from datapulse.api.dependencies import get_current_authenticated_user
from datapulse.api.main import app

client = TestClient(app)

USER_ID = UUID("11111111-1111-4111-8111-111111111111")
WORKSPACE_ID = UUID("22222222-2222-4222-8222-222222222222")
SECOND_WORKSPACE_ID = UUID("33333333-3333-4333-8333-333333333333")
UNAUTHORIZED_WORKSPACE_ID = UUID("44444444-4444-4444-8444-444444444444")


@pytest.fixture
def authenticated_client():
    """Authenticate a test user with access to two workspaces."""

    current_user = {
        "user": {
            "user_id": USER_ID,
        },
        "workspaces": [
            {
                "workspace_id": WORKSPACE_ID,
                "name": "Primary Workspace",
                "role": "OWNER",
            },
            {
                "workspace_id": SECOND_WORKSPACE_ID,
                "name": "Secondary Workspace",
                "role": "MEMBER",
            },
        ],
    }

    app.dependency_overrides[get_current_authenticated_user] = lambda: current_user

    yield client

    app.dependency_overrides.pop(get_current_authenticated_user, None)


def workspace_headers(workspace_id=WORKSPACE_ID):
    """Return headers selecting a workspace."""

    return {"X-Workspace-ID": str(workspace_id)}


def test_list_pipelines_requires_authentication():
    """Unauthenticated users must not list pipelines."""

    response = client.get("/api/v1/pipelines/")

    assert response.status_code == 401


@patch("datapulse.api.routes.pipelines.get_all_pipelines")
def test_list_pipelines(mock_get_all_pipelines, authenticated_client):
    """Test retrieval of pipelines in the selected workspace."""

    pipeline_id = uuid4()

    mock_get_all_pipelines.return_value = [
        {
            "id": 1,
            "pipeline_id": pipeline_id,
            "workspace_id": WORKSPACE_ID,
            "pipeline_name": "Customer ETL",
            "description": "Customer data processing",
            "status": "ACTIVE",
            "configuration": {"input_format": "csv"},
            "created_at": "2026-12-04T10:00:00+00:00",
            "updated_at": "2026-12-04T10:00:00+00:00",
        }
    ]

    response = authenticated_client.get(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["pipeline_name"] == "Customer ETL"
    assert response.json()[0]["workspace_id"] == str(WORKSPACE_ID)

    mock_get_all_pipelines.assert_called_once_with(WORKSPACE_ID)


@patch("datapulse.api.routes.pipelines.get_all_pipelines")
def test_list_pipelines_empty(mock_get_all_pipelines, authenticated_client):
    """Test listing pipelines when the selected workspace is empty."""

    mock_get_all_pipelines.return_value = []

    response = authenticated_client.get(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
    )

    assert response.status_code == 200
    assert response.json() == []

    mock_get_all_pipelines.assert_called_once_with(WORKSPACE_ID)


@patch("datapulse.api.routes.pipelines.get_all_pipelines")
def test_list_pipelines_uses_selected_workspace(
    mock_get_all_pipelines,
    authenticated_client,
):
    """Verify that the selected workspace controls the repository query."""

    mock_get_all_pipelines.return_value = []

    response = authenticated_client.get(
        "/api/v1/pipelines/",
        headers=workspace_headers(SECOND_WORKSPACE_ID),
    )

    assert response.status_code == 200
    mock_get_all_pipelines.assert_called_once_with(SECOND_WORKSPACE_ID)


def test_list_pipelines_rejects_unavailable_workspace(authenticated_client):
    """A user cannot select a workspace they do not belong to."""

    response = authenticated_client.get(
        "/api/v1/pipelines/",
        headers=workspace_headers(UNAUTHORIZED_WORKSPACE_ID),
    )

    assert response.status_code == 403


@patch("datapulse.api.routes.pipelines.get_pipeline_by_id")
@patch("datapulse.api.routes.pipelines.register_pipeline_with_files")
def test_register_pipeline(
    mock_register_pipeline,
    mock_get_pipeline_by_id,
    authenticated_client,
):
    """Test successful registration inside the selected workspace."""

    pipeline_id = uuid4()

    mock_register_pipeline.return_value = {
        "id": 1,
        "pipeline_id": pipeline_id,
    }

    mock_get_pipeline_by_id.return_value = {
        "id": 1,
        "pipeline_id": pipeline_id,
        "workspace_id": WORKSPACE_ID,
        "pipeline_name": "Customer ETL",
        "description": "Customer data processing",
        "status": "ACTIVE",
        "configuration": {"input_format": "csv"},
        "created_at": "2026-12-04T10:00:00+00:00",
        "updated_at": "2026-12-04T10:00:00+00:00",
    }

    response = authenticated_client.post(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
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
    assert response.json()["workspace_id"] == str(WORKSPACE_ID)

    mock_register_pipeline.assert_called_once()

    registration_kwargs = mock_register_pipeline.call_args.kwargs

    assert registration_kwargs["workspace_id"] == WORKSPACE_ID
    assert registration_kwargs["pipeline_name"] == "Customer ETL"

    mock_get_pipeline_by_id.assert_called_once_with(
        pipeline_id,
        workspace_id=WORKSPACE_ID,
    )


@patch("datapulse.api.routes.pipelines.register_pipeline_with_files")
def test_register_pipeline_uses_selected_workspace(
    mock_register_pipeline,
    authenticated_client,
):
    """Verify registration uses the explicitly selected workspace."""

    pipeline_id = uuid4()

    mock_register_pipeline.return_value = {
        "id": 1,
        "pipeline_id": pipeline_id,
    }

    with patch(
        "datapulse.api.routes.pipelines.get_pipeline_by_id"
    ) as mock_get_pipeline:
        mock_get_pipeline.return_value = {
            "id": 1,
            "pipeline_id": pipeline_id,
            "workspace_id": SECOND_WORKSPACE_ID,
            "pipeline_name": "Sales ETL",
            "description": None,
            "status": "ACTIVE",
            "configuration": {},
            "created_at": "2026-12-04T10:00:00+00:00",
            "updated_at": "2026-12-04T10:00:00+00:00",
        }

        response = authenticated_client.post(
            "/api/v1/pipelines/",
            headers=workspace_headers(SECOND_WORKSPACE_ID),
            data={
                "pipeline_name": "Sales ETL",
            },
            files={
                "script": (
                    "sales_pipeline.py",
                    b"print('Sales ETL')",
                    "text/x-python",
                )
            },
        )

    assert response.status_code == 201

    assert (
        mock_register_pipeline.call_args.kwargs["workspace_id"] == SECOND_WORKSPACE_ID
    )


def test_register_pipeline_missing_script(authenticated_client):
    """Test registration without the required Python script."""

    response = authenticated_client.post(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
        data={"pipeline_name": "Customer ETL"},
    )

    assert response.status_code == 422


def test_register_pipeline_invalid_script_extension(authenticated_client):
    """Test registration with an invalid script extension."""

    response = authenticated_client.post(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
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


def test_register_pipeline_invalid_configuration(authenticated_client):
    """Test registration with invalid JSON configuration."""

    response = authenticated_client.post(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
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


def test_register_pipeline_configuration_not_object(authenticated_client):
    """Test registration when configuration is valid JSON but not an object."""

    response = authenticated_client.post(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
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
    assert response.json()["detail"] == ("Configuration must be a JSON object.")


def test_register_pipeline_invalid_requirements_filename(authenticated_client):
    """Test registration with an invalid dependency filename."""

    response = authenticated_client.post(
        "/api/v1/pipelines/",
        headers=workspace_headers(),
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
