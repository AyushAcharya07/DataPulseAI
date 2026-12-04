from unittest.mock import MagicMock

import pytest

from datapulse.execution.docker_executor import DockerExecutor


@pytest.fixture
def execution_directories(tmp_path):
    script_directory = tmp_path / "script"
    input_directory = tmp_path / "input"
    output_directory = tmp_path / "output"

    script_directory.mkdir()
    input_directory.mkdir()
    output_directory.mkdir()

    script_path = script_directory / "pipeline.py"
    script_path.write_text("print('Pipeline executed')", encoding="utf-8")

    return script_path, input_directory, output_directory


def test_run_container_success(execution_directories, monkeypatch):
    script, input_dir, output_dir = execution_directories

    mock_result = MagicMock()
    mock_result.returncode = 0
    mock_result.stdout = "Pipeline executed"
    mock_result.stderr = ""

    mock_run = MagicMock(return_value=mock_result)

    monkeypatch.setattr(
        "datapulse.execution.docker_executor.subprocess.run",
        mock_run,
    )

    executor = DockerExecutor()

    result = executor.run_container(
        "datapulse-test:latest",
        script,
        input_dir,
        output_dir,
    )

    assert result["status"] == "SUCCESS"
    assert result["exit_code"] == 0
    assert result["stdout"] == "Pipeline executed"
    assert result["stderr"] == ""

    command = mock_run.call_args.args[0]

    assert command[0:2] == ["docker", "run"]
    assert "--network" in command
    assert "none" in command
    assert "--memory" in command
    assert "--cpus" in command
    assert "--read-only" in command
    assert "--cap-drop" in command


def test_run_container_failure(execution_directories, monkeypatch):
    script, input_dir, output_dir = execution_directories

    mock_result = MagicMock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "Pipeline error"

    monkeypatch.setattr(
        "datapulse.execution.docker_executor.subprocess.run",
        MagicMock(return_value=mock_result),
    )

    executor = DockerExecutor()

    result = executor.run_container(
        "datapulse-test:latest",
        script,
        input_dir,
        output_dir,
    )

    assert result["status"] == "FAILED"
    assert result["exit_code"] == 1
    assert result["stderr"] == "Pipeline error"


def test_run_container_timeout(execution_directories, monkeypatch):
    script, input_dir, output_dir = execution_directories

    import subprocess

    def mock_run(*args, **kwargs):
        raise subprocess.TimeoutExpired(
            cmd="docker run",
            timeout=300,
        )

    monkeypatch.setattr(
        "datapulse.execution.docker_executor.subprocess.run",
        mock_run,
    )

    executor = DockerExecutor()

    result = executor.run_container(
        "datapulse-test:latest",
        script,
        input_dir,
        output_dir,
    )

    assert result["status"] == "TIMEOUT"
    assert result["exit_code"] is None


def test_run_container_missing_script(
    execution_directories,
    monkeypatch,
):
    _, input_dir, output_dir = execution_directories

    executor = DockerExecutor()

    with pytest.raises(FileNotFoundError):
        executor.run_container(
            "datapulse-test:latest",
            input_dir / "missing.py",
            input_dir,
            output_dir,
        )


def test_run_container_missing_input_directory(
    execution_directories,
    monkeypatch,
):
    script, _, output_dir = execution_directories

    executor = DockerExecutor()

    with pytest.raises(NotADirectoryError):
        executor.run_container(
            "datapulse-test:latest",
            script,
            output_dir / "missing",
            output_dir,
        )
