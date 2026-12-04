from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest

from datapulse.db.execution_repository import (
    get_execution_by_id,
    get_execution_history,
    get_executions_by_pipeline,
    save_execution_report,
)


def test_get_execution_history():
    """Test retrieval of pipeline execution history."""

    expected_records = [
        {
            "id": 2,
            "pipeline_name": "sales_pipeline",
            "status": "SUCCESS",
        },
        {
            "id": 1,
            "pipeline_name": "sales_pipeline",
            "status": "SUCCESS",
        },
    ]

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = expected_records

    with patch(
        "datapulse.db.execution_repository.get_db_connection",
        return_value=mock_connection,
    ):
        records = get_execution_history()

    assert len(records) == 2
    assert records == expected_records
    assert records[0]["id"] == 2

    mock_connection.close.assert_called_once()


def test_get_executions_by_pipeline():
    """Test retrieving executions for a specific pipeline."""

    expected_records = [
        {
            "id": 2,
            "pipeline_name": "sales_pipeline",
            "status": "SUCCESS",
        }
    ]

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchall.return_value = expected_records

    with patch(
        "datapulse.db.execution_repository.get_db_connection",
        return_value=mock_connection,
    ):
        records = get_executions_by_pipeline("sales_pipeline")

    assert len(records) == 1
    assert records[0]["pipeline_name"] == "sales_pipeline"

    mock_cursor.execute.assert_called_once()
    assert mock_cursor.execute.call_args[0][1] == ("sales_pipeline", 50)

    mock_connection.close.assert_called_once()


def test_get_execution_by_id():
    """Test retrieving an execution using its UUID."""

    execution_id = "01079486-9baa-45ba-ad8a-90b6604416cd"

    expected_record = {
        "id": 2,
        "pipeline_name": "sales_pipeline",
        "status": "SUCCESS",
    }

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = expected_record

    with patch(
        "datapulse.db.execution_repository.get_db_connection",
        return_value=mock_connection,
    ):
        record = get_execution_by_id(execution_id)

    assert record == expected_record
    assert record["id"] == 2

    mock_cursor.execute.assert_called_once()
    assert mock_cursor.execute.call_args[0][1] == (UUID(execution_id),)

    mock_connection.close.assert_called_once()


def test_save_execution_report():
    """Test successful execution report persistence."""

    report = {
        "execution_id": "01079486-9baa-45ba-ad8a-90b6604416cd",
        "status": "SUCCESS",
        "started_at": "2026-12-03T13:11:27.668173+00:00",
        "completed_at": "2026-12-03T13:11:27.711597+00:00",
        "duration_seconds": 0.04,
        "metrics": {
            "source_records": 10,
            "processed_records": 10,
            "records_removed": 0,
        },
        "output_file": "output/processed_sales.csv",
        "error": None,
    }

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (3,)

    with patch(
        "datapulse.db.execution_repository.get_db_connection",
        return_value=mock_connection,
    ):
        record_id = save_execution_report(report, "sales_pipeline")

    assert record_id == 3

    mock_cursor.execute.assert_called_once()
    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()


def test_save_execution_report_rollback():
    """Test transaction rollback when report insertion fails."""

    report = {
        "execution_id": "01079486-9baa-45ba-ad8a-90b6604416cd",
        "status": "SUCCESS",
        "started_at": "2026-12-03T13:11:27.668173+00:00",
        "completed_at": "2026-12-03T13:11:27.711597+00:00",
        "duration_seconds": 0.04,
        "metrics": {
            "source_records": 10,
            "processed_records": 10,
            "records_removed": 0,
        },
        "output_file": "output/processed_sales.csv",
        "error": None,
    }

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.execute.side_effect = RuntimeError("Database insertion failed")

    with patch(
        "datapulse.db.execution_repository.get_db_connection",
        return_value=mock_connection,
    ):
        with pytest.raises(RuntimeError, match="Database insertion failed"):
            save_execution_report(report, "sales_pipeline")

    mock_connection.rollback.assert_called_once()
    mock_connection.close.assert_called_once()
