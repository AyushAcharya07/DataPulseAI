from unittest.mock import patch
from uuid import UUID

from fastapi.testclient import TestClient

from datapulse.api.dependencies import get_current_authenticated_user
from datapulse.api.main import app
from datapulse.api.routes.pipelines import (
    MAX_REQUIREMENTS_SIZE,
    MAX_SCRIPT_SIZE,
)

client = TestClient(app)

USER_ID = UUID("11111111-1111-4111-8111-111111111111")
WORKSPACE_ID = UUID("22222222-2222-4222-8222-222222222222")


def setup_authenticated_client():
    current_user = {
        "user": {"user_id": USER_ID},
        "workspaces": [
            {
                "workspace_id": WORKSPACE_ID,
                "name": "Primary Workspace",
                "role": "OWNER",
            }
        ],
    }

    app.dependency_overrides[get_current_authenticated_user] = lambda: current_user


def teardown_authenticated_client():
    app.dependency_overrides.pop(get_current_authenticated_user, None)


def test_register_pipeline_rejects_oversized_script():
    setup_authenticated_client()

    try:
        response = client.post(
            "/api/v1/pipelines/",
            headers={"X-Workspace-ID": str(WORKSPACE_ID)},
            data={"pipeline_name": "Large ETL"},
            files={
                "script": (
                    "large_pipeline.py",
                    b"x" * (MAX_SCRIPT_SIZE + 1),
                    "text/x-python",
                )
            },
        )

        assert response.status_code == 413
        assert response.json()["detail"] == (
            "Pipeline script exceeds the maximum allowed size of 5 MB."
        )

    finally:
        teardown_authenticated_client()


@patch("datapulse.api.routes.pipelines.register_pipeline_with_files")
def test_register_pipeline_rejects_oversized_requirements(
    mock_register_pipeline,
):
    setup_authenticated_client()

    try:
        response = client.post(
            "/api/v1/pipelines/",
            headers={"X-Workspace-ID": str(WORKSPACE_ID)},
            data={"pipeline_name": "Large Dependencies"},
            files=[
                (
                    "script",
                    (
                        "pipeline.py",
                        b"print('DataPulse')",
                        "text/x-python",
                    ),
                ),
                (
                    "requirements",
                    (
                        "requirements.txt",
                        b"x" * (MAX_REQUIREMENTS_SIZE + 1),
                        "text/plain",
                    ),
                ),
            ],
        )

        assert response.status_code == 413
        assert response.json()["detail"] == (
            "Requirements file exceeds the maximum allowed size of 1 MB."
        )

        mock_register_pipeline.assert_not_called()

    finally:
        teardown_authenticated_client()
