from pathlib import Path
from unittest.mock import MagicMock

import pytest

from datapulse.execution.docker_image_builder import DockerImageBuilder


def test_build_image_without_dependencies():
    builder = DockerImageBuilder()

    image = builder.build_image()

    assert image == "python:3.13-slim"


def test_build_image_with_requirements(tmp_path, monkeypatch):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pandas\nnumpy\n", encoding="utf-8")

    mock_run = MagicMock()
    mock_run.return_value.returncode = 0

    captured_files = {}

    def mock_docker_build(command, **kwargs):
        build_context = Path(command[-1])

        captured_files["dockerfile"] = (build_context / "Dockerfile").read_text(
            encoding="utf-8"
        )

        captured_files["requirements"] = (build_context / "requirements.txt").read_text(
            encoding="utf-8"
        )

        return mock_run.return_value

    monkeypatch.setattr(
        "datapulse.execution.docker_image_builder.subprocess.run",
        mock_docker_build,
    )

    builder = DockerImageBuilder()

    image = builder.build_image(requirements)

    assert image.startswith("datapulse-pipeline:")
    assert "FROM python:3.13-slim" in captured_files["dockerfile"]
    assert "pip install" in captured_files["dockerfile"]
    assert captured_files["requirements"] == "pandas\nnumpy\n"


def test_build_image_fails_when_requirements_missing(tmp_path):
    builder = DockerImageBuilder()

    missing_file = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        builder.build_image(missing_file)


def test_build_image_raises_error_on_docker_failure(tmp_path, monkeypatch):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pandas\n", encoding="utf-8")

    mock_run = MagicMock()
    mock_run.return_value.returncode = 1
    mock_run.return_value.stderr = "Docker build failed"

    monkeypatch.setattr(
        "datapulse.execution.docker_image_builder.subprocess.run",
        mock_run,
    )

    builder = DockerImageBuilder()

    with pytest.raises(RuntimeError, match="Docker image build failed"):
        builder.build_image(requirements)


def test_build_image_handles_timeout(tmp_path, monkeypatch):
    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pandas\n", encoding="utf-8")

    def mock_run(*args, **kwargs):
        raise __import__("subprocess").TimeoutExpired(
            cmd="docker build",
            timeout=600,
        )

    monkeypatch.setattr(
        "datapulse.execution.docker_image_builder.subprocess.run",
        mock_run,
    )

    builder = DockerImageBuilder()

    with pytest.raises(TimeoutError, match="exceeded the allowed time"):
        builder.build_image(requirements)
