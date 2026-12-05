from unittest.mock import patch
from uuid import UUID

import pytest

from datapulse.db.pipeline_repository import (
    get_all_pipelines,
    get_pipeline_by_id,
    register_pipeline,
    update_pipeline_status,
)

WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")
PIPELINE_ID = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")


def test_register_pipeline(mock_db_connection):
    """Test successful pipeline registration within a workspace."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (1, PIPELINE_ID)

    with patch("datapulse.db.pipeline_repository.uuid4") as mock_uuid:
        mock_uuid.return_value = PIPELINE_ID

        result = register_pipeline(
            pipeline_name="Test ETL",
            workspace_id=WORKSPACE_ID,
            description="Test pipeline",
            script_storage_key="pipelines/test/script.py",
            dependency_storage_key="pipelines/test/requirements.txt",
            configuration={"input_format": "csv"},
        )

    assert result["id"] == 1
    assert result["pipeline_id"] == PIPELINE_ID

    query_params = mock_cursor.execute.call_args.args[1]
    assert query_params[0] == PIPELINE_ID
    assert query_params[1] == WORKSPACE_ID

    mock_db_connection.commit.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_get_all_pipelines(mock_db_connection):
    """Test retrieving pipelines belonging to a workspace."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    expected_pipelines = [
        {
            "id": 1,
            "pipeline_name": "Customer ETL",
            "status": "ACTIVE",
        },
        {
            "id": 2,
            "pipeline_name": "Sales ETL",
            "status": "INACTIVE",
        },
    ]

    mock_cursor.fetchall.return_value = expected_pipelines

    result = get_all_pipelines(WORKSPACE_ID)

    assert result == expected_pipelines

    query, params = mock_cursor.execute.call_args.args
    assert "WHERE workspace_id = %s" in query
    assert params == (WORKSPACE_ID,)

    mock_cursor.fetchall.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_get_pipeline_by_id(mock_db_connection):
    """Test retrieving a pipeline by UUID within a workspace."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    expected_pipeline = {
        "id": 1,
        "pipeline_id": PIPELINE_ID,
        "workspace_id": WORKSPACE_ID,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
    }

    mock_cursor.fetchone.return_value = expected_pipeline

    result = get_pipeline_by_id(PIPELINE_ID, WORKSPACE_ID)

    assert result == expected_pipeline

    query, params = mock_cursor.execute.call_args.args
    assert "pipeline_id = %s" in query
    assert "workspace_id = %s" in query
    assert params == (PIPELINE_ID, WORKSPACE_ID)

    mock_db_connection.close.assert_called_once()


def test_get_pipeline_by_id_does_not_find_other_workspace(
    mock_db_connection,
):
    """A pipeline outside the requested workspace must not be returned."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = None

    other_workspace_id = UUID("22222222-2222-4222-8222-222222222222")

    result = get_pipeline_by_id(PIPELINE_ID, other_workspace_id)

    assert result is None

    query, params = mock_cursor.execute.call_args.args
    assert "workspace_id = %s" in query
    assert params == (PIPELINE_ID, other_workspace_id)

    mock_db_connection.close.assert_called_once()


def test_update_pipeline_status(mock_db_connection):
    """Test updating pipeline status within a workspace."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value
    expected_result = (PIPELINE_ID, "INACTIVE")
    mock_cursor.fetchone.return_value = expected_result

    result = update_pipeline_status(
        PIPELINE_ID,
        WORKSPACE_ID,
        "INACTIVE",
    )

    assert result == expected_result

    query, params = mock_cursor.execute.call_args.args
    assert "workspace_id = %s" in query
    assert params == ("INACTIVE", PIPELINE_ID, WORKSPACE_ID)

    mock_db_connection.commit.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_update_pipeline_status_invalid_status():
    """Test that invalid pipeline statuses are rejected."""

    with pytest.raises(
        ValueError,
        match="Status must be ACTIVE or INACTIVE",
    ):
        update_pipeline_status(
            PIPELINE_ID,
            WORKSPACE_ID,
            "PAUSED",
        )


def test_register_pipeline_rollback(mock_db_connection):
    """Test database rollback when pipeline registration fails."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value
    mock_cursor.execute.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        register_pipeline(
            pipeline_name="Failed ETL",
            workspace_id=WORKSPACE_ID,
            description="Testing rollback",
        )

    mock_db_connection.rollback.assert_called_once()
    mock_db_connection.commit.assert_not_called()
    mock_db_connection.close.assert_called_once()


def test_register_pipeline_with_provided_uuid(mock_db_connection):
    """Test registration using a caller-provided pipeline UUID."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (1, PIPELINE_ID)

    with patch("datapulse.db.pipeline_repository.uuid4") as mock_uuid:
        result = register_pipeline(
            pipeline_name="API Test Pipeline",
            workspace_id=WORKSPACE_ID,
            script_storage_key="pipelines/test/pipeline.py",
            pipeline_id=PIPELINE_ID,
        )

    assert result["id"] == 1
    assert result["pipeline_id"] == PIPELINE_ID

    mock_uuid.assert_not_called()
    mock_db_connection.commit.assert_called_once()
    mock_db_connection.close.assert_called_once()
