from unittest.mock import patch
from uuid import UUID

import pytest

from datapulse.db.pipeline_repository import (
    get_all_pipelines,
    get_pipeline_by_id,
    register_pipeline,
    update_pipeline_status,
)


def test_register_pipeline(mock_db_connection):
    """Test successful pipeline registration."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    mock_cursor.fetchone.return_value = (
        1,
        UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de"),
    )

    with patch("datapulse.db.pipeline_repository.uuid4") as mock_uuid:
        mock_uuid.return_value = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

        result = register_pipeline(
            pipeline_name="Test ETL",
            description="Test pipeline",
            script_storage_key="pipelines/test/script.py",
            dependency_storage_key="pipelines/test/requirements.txt",
            configuration={"input_format": "csv"},
        )

    assert result["id"] == 1
    assert result["pipeline_id"] == mock_uuid.return_value

    mock_db_connection.commit.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_get_all_pipelines(mock_db_connection):
    """Test retrieving all registered pipelines."""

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

    result = get_all_pipelines()

    assert result == expected_pipelines
    mock_cursor.fetchall.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_get_pipeline_by_id(mock_db_connection):
    """Test retrieving a pipeline using its UUID."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    expected_pipeline = {
        "id": 1,
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
    }

    mock_cursor.fetchone.return_value = expected_pipeline

    result = get_pipeline_by_id(pipeline_id)

    assert result == expected_pipeline
    mock_cursor.execute.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_update_pipeline_status(mock_db_connection):
    """Test updating the status of a registered pipeline."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    expected_result = (pipeline_id, "INACTIVE")

    mock_cursor.fetchone.return_value = expected_result

    result = update_pipeline_status(pipeline_id, "INACTIVE")

    assert result == expected_result
    mock_cursor.execute.assert_called_once()
    mock_db_connection.commit.assert_called_once()
    mock_db_connection.close.assert_called_once()


def test_update_pipeline_status_invalid_status():
    """Test that invalid pipeline statuses are rejected."""

    with pytest.raises(
        ValueError,
        match="Status must be ACTIVE or INACTIVE",
    ):
        update_pipeline_status(
            "44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de",
            "PAUSED",
        )


def test_register_pipeline_rollback(mock_db_connection):
    """Test database rollback when pipeline registration fails."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    mock_cursor.execute.side_effect = Exception("Database error")

    with pytest.raises(Exception, match="Database error"):
        register_pipeline(
            pipeline_name="Failed ETL",
            description="Testing rollback",
        )

    mock_db_connection.rollback.assert_called_once()
    mock_db_connection.commit.assert_not_called()
    mock_db_connection.close.assert_called_once()


def test_register_pipeline_with_provided_uuid(mock_db_connection):
    """Test registration using a caller-provided pipeline UUID."""

    mock_cursor = mock_db_connection.cursor.return_value.__enter__.return_value

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    mock_cursor.fetchone.return_value = (1, pipeline_id)

    with patch("datapulse.db.pipeline_repository.uuid4") as mock_uuid:
        result = register_pipeline(
            pipeline_name="API Test Pipeline",
            script_storage_key="pipelines/test/pipeline.py",
            pipeline_id=pipeline_id,
        )

    assert result["id"] == 1
    assert result["pipeline_id"] == pipeline_id

    mock_uuid.assert_not_called()
    mock_db_connection.commit.assert_called_once()
    mock_db_connection.close.assert_called_once()
