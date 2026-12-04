from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest

from datapulse.execution.execution_service import (
    execute_registered_pipeline,
)


@pytest.fixture
def execution_dependencies(tmp_path):
    """Provide mocked dependencies for registered pipeline execution."""

    pipeline_id = UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de")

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
        "pipeline_id": pipeline_id,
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
        "pipeline_id": pipeline_id,
        "resolved_pipeline": resolved_pipeline,
        "resolver": resolver,
        "image_builder": image_builder,
        "docker_executor": docker_executor,
        "input_directory": input_directory,
        "output_directory": output_directory,
    }


def test_execute_registered_pipeline_success(execution_dependencies):
    dependencies = execution_dependencies

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=101,
    ) as save_report:
        result = execute_registered_pipeline(
            pipeline_id=dependencies["pipeline_id"],
            input_directory=dependencies["input_directory"],
            output_directory=dependencies["output_directory"],
            resolver=dependencies["resolver"],
            image_builder=dependencies["image_builder"],
            docker_executor=dependencies["docker_executor"],
        )

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": 0,
        "processed_records": 0,
        "records_removed": 0,
    }

    assert report["error"] is None
    assert report["execution_details"]["container_name"] == "datapulse-test"
    assert report["execution_details"]["exit_code"] == 0

    assert result["database_record_id"] == 101

    dependencies["resolver"].resolve_pipeline.assert_called_once_with(
        dependencies["pipeline_id"]
    )

    dependencies["image_builder"].build_image.assert_called_once_with(None)

    dependencies["docker_executor"].run_container.assert_called_once()

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once_with(
        dependencies["resolved_pipeline"]
    )


def test_execute_registered_pipeline_failure(execution_dependencies):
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
        result = execute_registered_pipeline(
            pipeline_id=dependencies["pipeline_id"],
            input_directory=dependencies["input_directory"],
            output_directory=dependencies["output_directory"],
            resolver=dependencies["resolver"],
            image_builder=dependencies["image_builder"],
            docker_executor=dependencies["docker_executor"],
        )

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "DockerExecutionError"
    assert "Invalid input data" in report["error"]["message"]
    assert report["error"]["stage"] == "EXECUTION"

    assert report["execution_details"]["exit_code"] == 1
    assert result["database_record_id"] == 102

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_timeout(execution_dependencies):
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
        result = execute_registered_pipeline(
            pipeline_id=dependencies["pipeline_id"],
            input_directory=dependencies["input_directory"],
            output_directory=dependencies["output_directory"],
            resolver=dependencies["resolver"],
            image_builder=dependencies["image_builder"],
            docker_executor=dependencies["docker_executor"],
        )

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "TimeoutError"
    assert report["error"]["stage"] == "EXECUTION"
    assert report["execution_details"]["status"] == "TIMEOUT"

    assert result["database_record_id"] == 103

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_cleans_workspace_on_image_build_error(
    execution_dependencies,
):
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
        execute_registered_pipeline(
            pipeline_id=dependencies["pipeline_id"],
            input_directory=dependencies["input_directory"],
            output_directory=dependencies["output_directory"],
            resolver=dependencies["resolver"],
            image_builder=dependencies["image_builder"],
            docker_executor=dependencies["docker_executor"],
        )

    dependencies["resolver"].cleanup_workspace.assert_called_once_with(
        dependencies["resolved_pipeline"]
    )

    dependencies["docker_executor"].run_container.assert_not_called()
    save_report.assert_not_called()


def test_execute_registered_pipeline_not_found(execution_dependencies):
    dependencies = execution_dependencies

    dependencies["resolver"].resolve_pipeline.side_effect = LookupError(
        f"Pipeline not found: {dependencies['pipeline_id']}"
    )

    with (
        patch(
            "datapulse.execution.execution_service.save_execution_report"
        ) as save_report,
        pytest.raises(LookupError, match="Pipeline not found"),
    ):
        execute_registered_pipeline(
            pipeline_id=dependencies["pipeline_id"],
            input_directory=dependencies["input_directory"],
            output_directory=dependencies["output_directory"],
            resolver=dependencies["resolver"],
            image_builder=dependencies["image_builder"],
            docker_executor=dependencies["docker_executor"],
        )

    dependencies["image_builder"].build_image.assert_not_called()
    dependencies["docker_executor"].run_container.assert_not_called()
    dependencies["resolver"].cleanup_workspace.assert_not_called()

    save_report.assert_not_called()


def test_execute_registered_pipeline_inactive(execution_dependencies):
    dependencies = execution_dependencies

    dependencies["resolver"].resolve_pipeline.side_effect = RuntimeError(
        "Cannot resolve an inactive pipeline."
    )

    with (
        patch(
            "datapulse.execution.execution_service.save_execution_report"
        ) as save_report,
        pytest.raises(RuntimeError, match="inactive pipeline"),
    ):
        execute_registered_pipeline(
            pipeline_id=dependencies["pipeline_id"],
            input_directory=dependencies["input_directory"],
            output_directory=dependencies["output_directory"],
            resolver=dependencies["resolver"],
            image_builder=dependencies["image_builder"],
            docker_executor=dependencies["docker_executor"],
        )

    dependencies["image_builder"].build_image.assert_not_called()
    dependencies["docker_executor"].run_container.assert_not_called()
    dependencies["resolver"].cleanup_workspace.assert_not_called()

    save_report.assert_not_called()
