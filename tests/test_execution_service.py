from unittest.mock import patch
from uuid import UUID

import pytest

from datapulse.execution.execution_service import (
    execute_registered_pipeline,
)


def test_execute_registered_pipeline_success():
    """Test successful execution of an active registered pipeline."""

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    registered_pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
    }

    execution_report = {
        "execution_id": "test-execution-123",
        "status": "SUCCESS",
        "metrics": {
            "source_records": 100,
            "processed_records": 95,
            "records_removed": 5,
        },
    }

    with (
        patch(
            "datapulse.execution.execution_service.get_pipeline_by_id",
            return_value=registered_pipeline,
        ) as mock_get_pipeline,
        patch(
            "datapulse.execution.execution_service.save_execution_report",
            return_value=10,
        ) as mock_save_report,
    ):
        result = execute_registered_pipeline(
            pipeline_id,
            lambda: execution_report,
        )

    assert result["execution_report"] == execution_report
    assert result["database_record_id"] == 10

    mock_get_pipeline.assert_called_once_with(pipeline_id)

    mock_save_report.assert_called_once_with(
        execution_report,
        "Customer ETL",
        pipeline_id=pipeline_id,
    )


def test_execute_registered_pipeline_not_found():
    """Test that execution is rejected for an unregistered pipeline."""

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    with (
        patch(
            "datapulse.execution.execution_service.get_pipeline_by_id",
            return_value=None,
        ),
        patch(
            "datapulse.execution.execution_service.save_execution_report",
        ) as mock_save_report,
    ):
        with pytest.raises(LookupError, match="Pipeline not found"):
            execute_registered_pipeline(
                pipeline_id,
                lambda: {"status": "SUCCESS"},
            )

    mock_save_report.assert_not_called()


def test_execute_registered_pipeline_inactive():
    """Test that execution is rejected for an inactive pipeline."""

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    registered_pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "INACTIVE",
    }

    def pipeline_function():
        pytest.fail("Inactive pipeline should not execute.")

    with (
        patch(
            "datapulse.execution.execution_service.get_pipeline_by_id",
            return_value=registered_pipeline,
        ),
        patch(
            "datapulse.execution.execution_service.save_execution_report",
        ) as mock_save_report,
    ):
        with pytest.raises(RuntimeError, match="is not active"):
            execute_registered_pipeline(
                pipeline_id,
                pipeline_function,
            )

    mock_save_report.assert_not_called()


def test_execute_registered_pipeline_execution_failure():
    """Test that pipeline exceptions produce and persist a FAILED report."""

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    registered_pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
    }

    def failing_pipeline():
        raise ValueError("Invalid input dataset")

    with (
        patch(
            "datapulse.execution.execution_service.get_pipeline_by_id",
            return_value=registered_pipeline,
        ),
        patch(
            "datapulse.execution.execution_service.save_execution_report",
            return_value=11,
        ) as mock_save_report,
    ):
        result = execute_registered_pipeline(
            pipeline_id,
            failing_pipeline,
        )

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "ValueError"
    assert report["error"]["message"] == "Invalid input dataset"
    assert report["error"]["stage"] == "EXECUTION"

    assert result["database_record_id"] == 11

    mock_save_report.assert_called_once()

    saved_report = mock_save_report.call_args.args[0]

    assert saved_report == report
    assert mock_save_report.call_args.kwargs["pipeline_id"] == pipeline_id


def test_execute_registered_pipeline_with_failed_report():
    """Test persistence when the pipeline returns a FAILED report."""

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

    registered_pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
    }

    failed_report = {
        "execution_id": "test-failed-execution",
        "status": "FAILED",
        "metrics": {
            "source_records": 100,
            "processed_records": 0,
            "records_removed": 0,
        },
        "error": {
            "type": "FileNotFoundError",
            "message": "Input file not found",
            "stage": "EXTRACTION",
        },
    }

    with (
        patch(
            "datapulse.execution.execution_service.get_pipeline_by_id",
            return_value=registered_pipeline,
        ),
        patch(
            "datapulse.execution.execution_service.save_execution_report",
            return_value=12,
        ) as mock_save_report,
    ):
        result = execute_registered_pipeline(
            pipeline_id,
            lambda: failed_report,
        )

    assert result["execution_report"] == failed_report
    assert result["execution_report"]["status"] == "FAILED"
    assert result["database_record_id"] == 12

    mock_save_report.assert_called_once_with(
        failed_report,
        "Customer ETL",
        pipeline_id=pipeline_id,
    )
