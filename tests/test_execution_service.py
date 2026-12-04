import json
from unittest.mock import MagicMock, patch
from uuid import UUID

import pytest

from datapulse.execution.execution_service import execute_registered_pipeline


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


def _execute(dependencies):
    """Execute the registered pipeline using fixture dependencies."""

    return execute_registered_pipeline(
        pipeline_id=dependencies["pipeline_id"],
        input_directory=dependencies["input_directory"],
        output_directory=dependencies["output_directory"],
        resolver=dependencies["resolver"],
        image_builder=dependencies["image_builder"],
        docker_executor=dependencies["docker_executor"],
    )


def _successful_docker_result():
    return {
        "container_name": "datapulse-test",
        "exit_code": 0,
        "stdout": "Pipeline completed",
        "stderr": "",
        "status": "SUCCESS",
    }


def _write_metadata(output_directory, metadata):
    """Write metadata as if the Docker pipeline created it."""

    report_file = output_directory / ".datapulse_execution_report.json"
    report_file.write_text(json.dumps(metadata), encoding="utf-8")


def test_execute_registered_pipeline_success(execution_dependencies):
    dependencies = execution_dependencies

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=101,
    ) as save_report:
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }
    assert report["output_file"] is None
    assert report["metadata_warning"] is None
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


def test_execute_registered_pipeline_with_metadata(execution_dependencies):
    dependencies = execution_dependencies

    output_file = dependencies["output_directory"] / "processed_customers.csv"

    metadata_report = {
        "metrics": {
            "source_records": 3,
            "processed_records": 3,
            "records_removed": 0,
        },
        "output_file": "processed_customers.csv",
    }

    def run_container_with_metadata(**kwargs):
        output_file.write_text(
            "id,name,city\n1,ALICE,Pune\n",
            encoding="utf-8",
        )

        _write_metadata(dependencies["output_directory"], metadata_report)

        return _successful_docker_result()

    dependencies[
        "docker_executor"
    ].run_container.side_effect = run_container_with_metadata

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=104,
    ) as save_report:
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": 3,
        "processed_records": 3,
        "records_removed": 0,
    }
    assert report["output_file"] == "processed_customers.csv"
    assert report["metadata_warning"] is None
    assert report["error"] is None

    assert result["database_record_id"] == 104

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_with_invalid_metadata(execution_dependencies):
    dependencies = execution_dependencies

    def run_container_with_invalid_metadata(**kwargs):
        report_file = (
            dependencies["output_directory"] / ".datapulse_execution_report.json"
        )
        report_file.write_text("{invalid json", encoding="utf-8")

        return _successful_docker_result()

    dependencies[
        "docker_executor"
    ].run_container.side_effect = run_container_with_invalid_metadata

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=105,
    ) as save_report:
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }
    assert report["output_file"] is None
    assert report["error"] is None

    assert report["metadata_warning"]["type"] == "MetadataValidationError"
    assert report["metadata_warning"]["stage"] == "METADATA"

    assert result["database_record_id"] == 105

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_rejects_output_path_traversal(
    execution_dependencies,
):
    dependencies = execution_dependencies

    def run_container_with_unsafe_path(**kwargs):
        _write_metadata(
            dependencies["output_directory"],
            {
                "metrics": {
                    "source_records": 3,
                    "processed_records": 3,
                    "records_removed": 0,
                },
                "output_file": "../outside.csv",
            },
        )

        return _successful_docker_result()

    dependencies[
        "docker_executor"
    ].run_container.side_effect = run_container_with_unsafe_path

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=106,
    ) as save_report:
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"]["source_records"] is None
    assert report["output_file"] is None
    assert report["error"] is None
    assert report["metadata_warning"]["type"] == "MetadataValidationError"

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once()


@pytest.mark.parametrize(
    "invalid_value",
    [-1, True, 3.5, "3"],
)
def test_execute_registered_pipeline_rejects_invalid_metrics(
    execution_dependencies,
    invalid_value,
):
    dependencies = execution_dependencies

    def run_container_with_invalid_metrics(**kwargs):
        _write_metadata(
            dependencies["output_directory"],
            {
                "metrics": {
                    "source_records": invalid_value,
                    "processed_records": 3,
                    "records_removed": 0,
                },
                "output_file": None,
            },
        )

        return _successful_docker_result()

    dependencies[
        "docker_executor"
    ].run_container.side_effect = run_container_with_invalid_metrics

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=107,
    ) as save_report:
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }
    assert report["metadata_warning"]["type"] == "MetadataValidationError"
    assert report["error"] is None

    save_report.assert_called_once()
    dependencies["resolver"].cleanup_workspace.assert_called_once()


def test_execute_registered_pipeline_removes_stale_metadata_report(
    execution_dependencies,
):
    dependencies = execution_dependencies

    report_file = dependencies["output_directory"] / ".datapulse_execution_report.json"

    _write_metadata(
        dependencies["output_directory"],
        {
            "metrics": {
                "source_records": 999,
                "processed_records": 999,
                "records_removed": 0,
            },
            "output_file": None,
        },
    )

    def verify_stale_report_removed(**kwargs):
        assert not report_file.exists()
        return _successful_docker_result()

    dependencies[
        "docker_executor"
    ].run_container.side_effect = verify_stale_report_removed

    with patch(
        "datapulse.execution.execution_service.save_execution_report",
        return_value=108,
    ) as save_report:
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "SUCCESS"
    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }

    save_report.assert_called_once()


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
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "DockerExecutionError"
    assert "Invalid input data" in report["error"]["message"]
    assert report["error"]["stage"] == "EXECUTION"

    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }
    assert report["metadata_warning"] is None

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
        result = _execute(dependencies)

    report = result["execution_report"]

    assert report["status"] == "FAILED"
    assert report["error"]["type"] == "TimeoutError"
    assert report["error"]["stage"] == "EXECUTION"
    assert report["execution_details"]["status"] == "TIMEOUT"

    assert report["metrics"] == {
        "source_records": None,
        "processed_records": None,
        "records_removed": None,
    }
    assert report["metadata_warning"] is None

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
        _execute(dependencies)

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
        _execute(dependencies)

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
        _execute(dependencies)

    dependencies["image_builder"].build_image.assert_not_called()
    dependencies["docker_executor"].run_container.assert_not_called()
    dependencies["resolver"].cleanup_workspace.assert_not_called()

    save_report.assert_not_called()
