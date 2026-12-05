from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest

from datapulse.db.execution_repository import (
    get_execution_by_id,
    get_execution_history,
    get_executions_by_pipeline,
    save_execution_report,
)

WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")
OTHER_WORKSPACE_ID = UUID("22222222-2222-4222-8222-222222222222")
EXECUTION_ID = UUID("01079486-9baa-45ba-ad8a-90b6604416cd")
PIPELINE_ID = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")


@pytest.fixture
def execution_report():
    return {
        "execution_id": str(EXECUTION_ID),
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
        "metadata_warning": None,
    }


@pytest.fixture
def mock_execution_connection():
    connection = MagicMock()
    cursor = connection.cursor.return_value.__enter__.return_value

    with patch(
        "datapulse.db.execution_repository.get_db_connection",
        return_value=connection,
    ):
        yield connection, cursor


def test_get_execution_history(mock_execution_connection):
    """Test retrieval of execution history scoped to a workspace."""

    connection, cursor = mock_execution_connection

    expected_records = [
        {
            "id": 2,
            "pipeline_name": "sales_pipeline",
            "workspace_id": WORKSPACE_ID,
            "status": "SUCCESS",
        },
        {
            "id": 1,
            "pipeline_name": "sales_pipeline",
            "workspace_id": WORKSPACE_ID,
            "status": "SUCCESS",
        },
    ]

    cursor.fetchall.return_value = expected_records

    records = get_execution_history(WORKSPACE_ID)

    assert records == expected_records
    assert len(records) == 2

    query, params = cursor.execute.call_args.args

    assert "WHERE workspace_id = %s" in query
    assert params == (WORKSPACE_ID, 50)

    connection.close.assert_called_once()


def test_get_executions_by_pipeline(mock_execution_connection):
    """Test pipeline execution history is workspace-scoped."""

    connection, cursor = mock_execution_connection

    expected_records = [
        {
            "id": 2,
            "pipeline_name": "sales_pipeline",
            "workspace_id": WORKSPACE_ID,
            "status": "SUCCESS",
        }
    ]

    cursor.fetchall.return_value = expected_records

    records = get_executions_by_pipeline(
        "sales_pipeline",
        WORKSPACE_ID,
    )

    assert records == expected_records
    assert len(records) == 1

    query, params = cursor.execute.call_args.args

    assert "pipeline_name = %s" in query
    assert "workspace_id = %s" in query
    assert params == ("sales_pipeline", WORKSPACE_ID, 50)

    connection.close.assert_called_once()


def test_get_execution_by_id(mock_execution_connection):
    """Test execution lookup is scoped to the requested workspace."""

    connection, cursor = mock_execution_connection

    expected_record = {
        "id": 2,
        "execution_id": EXECUTION_ID,
        "workspace_id": WORKSPACE_ID,
        "pipeline_name": "sales_pipeline",
        "status": "SUCCESS",
    }

    cursor.fetchone.return_value = expected_record

    record = get_execution_by_id(EXECUTION_ID, WORKSPACE_ID)

    assert record == expected_record

    query, params = cursor.execute.call_args.args

    assert "execution_id = %s" in query
    assert "workspace_id = %s" in query
    assert params == (EXECUTION_ID, WORKSPACE_ID)

    connection.close.assert_called_once()


def test_get_execution_by_id_does_not_return_other_workspace(
    mock_execution_connection,
):
    """An execution outside the requested workspace must not be returned."""

    connection, cursor = mock_execution_connection
    cursor.fetchone.return_value = None

    record = get_execution_by_id(EXECUTION_ID, OTHER_WORKSPACE_ID)

    assert record is None

    query, params = cursor.execute.call_args.args

    assert "workspace_id = %s" in query
    assert params == (EXECUTION_ID, OTHER_WORKSPACE_ID)

    connection.close.assert_called_once()


def test_save_execution_report(
    mock_execution_connection,
    execution_report,
):
    """Test successful execution persistence with workspace ownership."""

    connection, cursor = mock_execution_connection
    cursor.fetchone.return_value = (3,)

    record_id = save_execution_report(
        execution_report,
        "sales_pipeline",
        workspace_id=WORKSPACE_ID,
        pipeline_id=PIPELINE_ID,
    )

    assert record_id == 3

    query, params = cursor.execute.call_args.args

    assert "INSERT INTO pipeline_executions" in query
    assert "workspace_id" in query

    assert params[0] == EXECUTION_ID
    assert params[1] == PIPELINE_ID
    assert params[2] == WORKSPACE_ID
    assert params[3] == "sales_pipeline"

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_save_execution_report_without_registered_pipeline(
    mock_execution_connection,
    execution_report,
):
    """Generic executions still require a workspace but may omit pipeline ID."""

    connection, cursor = mock_execution_connection
    cursor.fetchone.return_value = (4,)

    record_id = save_execution_report(
        execution_report,
        "standalone_etl",
        workspace_id=WORKSPACE_ID,
    )

    assert record_id == 4

    _, params = cursor.execute.call_args.args

    assert params[1] is None
    assert params[2] == WORKSPACE_ID
    assert params[3] == "standalone_etl"

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_save_execution_report_rollback(
    mock_execution_connection,
    execution_report,
):
    """Test transaction rollback when report insertion fails."""

    connection, cursor = mock_execution_connection

    cursor.execute.side_effect = RuntimeError("Database insertion failed")

    with pytest.raises(
        RuntimeError,
        match="Database insertion failed",
    ):
        save_execution_report(
            execution_report,
            "sales_pipeline",
            workspace_id=WORKSPACE_ID,
            pipeline_id=PIPELINE_ID,
        )

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()
