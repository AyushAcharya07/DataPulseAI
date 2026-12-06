from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest

from datapulse.execution.execution_service import (
    execute_pipeline,
    execute_registered_pipeline,
)

PIPELINE_ID = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")
WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")


@pytest.fixture
def execution_dependencies(tmp_path):
    """Provide mocked dependencies for registered pipeline execution."""

    workspace = tmp_path / "workspace"
    script_directory = workspace / "script"
    script_directory.mkdir(parents=True)

    script_path = script_directory / "customer_pipeline.py"
    script_path.write_text("print('Customer ETL')", encoding="utf-8")

    input_directory = tmp_path / "input"
    output_directory = tmp_path / "output"

    input_directory.mkdir()
    output_directory.mkdir()

    resolved_pipeline = {
        "pipeline_id": PIPELINE_ID,
        "workspace_id": WORKSPACE_ID,
        "pipeline_name": "Customer ETL",
        "script_path": script_path,
        "dependency_path": None,
        "configuration": {},
        "workspace_path": workspace,
    }

    resolver = MagicMock()
    resolver.resolve_pipeline.return_value = resolved_pipeline

    image_builder = MagicMock()
    image_builder.build_image.return_value = "datapulse-pipeline:test"

    docker_executor = MagicMock()
    docker_executor.run_container.return_value = {
        "container_name": "datapulse-test",
        "exit_code": 0,
        "stdout": "Pipeline completed",
        "stderr": "",
        "status": "SUCCESS",
    }

    return {
        "pipeline_id": PIPELINE_ID,
        "workspace_id": WORKSPACE_ID,
        "resolved_pipeline": resolved_pipeline,
        "resolver": resolver,
        "image_builder": image_builder,
        "docker_executor": docker_executor,
        "input_directory": input_directory,
        "output_directory": output_directory,
    }


def _execute_with_dependencies(dependencies):
    return execute_registered_pipeline(
        pipeline_id=dependencies["pipeline_id"],
        input_directory=dependencies["input_directory"],
        output_directory=dependencies["output_directory"],
        workspace_id=dependencies["workspace_id"],
        resolver=dependencies["resolver"],
        image_builder=dependencies["image_builder"],
        docker_executor=dependencies["docker_executor"],
    )


def test_execute_registered_pipeline_success(execution_dependencies):
    """Test successful Docker execution and workspace-aware persistence."""

    dependencies = execution_dependencies

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=101,
    ) as save_report:
        result = _execute_with_dependencies(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }

    assert report["error"] is None
    assert report["execution_details"]["container_name"] == "datapulse-test"
    assert report["execution_details"]["exit_code"] == 0
    assert result["database_record_id"] == 101

    dependencies["resolver"].resolve_pipeline.assert_called_once_with(
        dependencies["pipeline_id"],
        dependencies["workspace_id"],
    )

    dependencies["image_builder"].build_image.assert_called_once_with(None)
    dependencies["docker_executor"].run_container.assert_called_once()

    save_report.assert_called_once()

    saved_report, saved_pipeline_name = save_report.call_args.args

    assert saved_report == report
    assert saved_pipeline_name == "Customer ETL"
    assert save_report.call_args.kwargs == {
        "pipeline_id": dependencies["pipeline_id"],
        "workspace_id": dependencies["workspace_id"],
    }

    dependencies["resolver"].cleanup_workspace.assert_called_once_with(
        dependencies["resolved_pipeline"]
    )


def test_execute_registered_pipeline_failure(execution_dependencies):
    """Test persistence of a failed Docker execution."""

    dependencies = execution_dependencies

    dependencies["docker_executor"].run_container.return_value = {
        "container_name": "datapulse-test",
        "exit_code": 1,
        "stdout": "",
        "stderr": "ValueError: Invalid input data",
        "status": "FAILED",
    }

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=102,
    ) as save_report:
        result = _execute_with_dependencies(dependencies)

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "DockerExecutionError"
    assert "Invalid input data" in report["error"]["message"]
    assert report["error"]["stage"] == "EXECUTION"
    assert result["database_record_id"] == 102

    assert save_report.call_args.kwargs["workspace_id"] == WORKSPACE_ID
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_timeout(execution_dependencies):
    """Test timeout handling and workspace-aware persistence."""

    dependencies = execution_dependencies

    dependencies["docker_executor"].run_container.return_value = {
        "container_name": "datapulse-test",
        "exit_code": None,
        "stdout": "",
        "stderr": "Execution timed out",
        "status": "TIMEOUT",
    }

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=103,
    ) as save_report:
        result = _execute_with_dependencies(dependencies)

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "TimeoutError"
    assert report["error"]["stage"] == "EXECUTION"
    assert report["execution_details"]["status"] == "TIMEOUT"
    assert result["database_record_id"] == 103

    assert save_report.call_args.kwargs["workspace_id"] == WORKSPACE_ID
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_cleans_workspace_on_image_build_error(
    execution_dependencies,
):
    """Test cleanup when Docker image construction fails."""

    dependencies = execution_dependencies

    dependencies["image_builder"].build_image.side_effect = RuntimeError(
        "Docker image build failed"
    )

    with (
        patch(
            "datapulse.execution.execution_service.save_execution_report"
        ) as save_report,
        pytest.raises(RuntimeError, match="Docker image build failed"),
    ):
        _execute_with_dependencies(dependencies)

    dependencies["resolver"].cleanup_workspace.assert_called_once_with(
        dependencies["resolved_pipeline"]
    )

    dependencies["docker_executor"].run_container.assert_not_called()
    save_report.assert_not_called()


def test_execute_pipeline_persists_generic_execution_in_workspace():
    """Generic pipeline execution must also persist workspace ownership."""

    execution_report = {
        "execution_id": "01079486-9baa-45ba-ad8a-90b6604416cd",
        "status": "SUCCESS",
        "metrics": {
            "source_records": 10,
            "processed_records": 10,
            "records_removed": 0,
        },
    }

    pipeline_function = MagicMock(return_value=execution_report)

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=201,
    ) as save_report:
        result = execute_pipeline(
            pipeline_function,
            "standalone_etl",
            workspace_id=WORKSPACE_ID,
        )

    assert result["execution_report"] == execution_report
    assert result["database_record_id"] == 201

    pipeline_function.assert_called_once_with()

    save_report.assert_called_once_with(
        execution_report,
        "standalone_etl",
        workspace_id=WORKSPACE_ID,
    )
