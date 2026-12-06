from unittest.mock import MagicMock
from uuid import UUID

import pytest

from datapulse.services.pipeline_service import register_pipeline_with_files
from datapulse.storage.local_storage import LocalStorage

WORKSPACE_ID = UUID("11111111-1111-4111-8111-111111111111")


def test_register_pipeline_with_files(tmp_path):
    """Test successful pipeline registration with uploaded files."""

    script = tmp_path / "pipeline.py"
    script.write_text("print('Hello DataPulse')", encoding="utf-8")

    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pandas", encoding="utf-8")

    storage = MagicMock()
    register_function = MagicMock(
        return_value={
            "id": 1,
            "pipeline_id": UUID("44a9cb16-18be-4fd2-b5fb-db7f6b9ed2de"),
        }
    )

    result = register_pipeline_with_files(
        pipeline_name="Test ETL",
        script_path=script,
        workspace_id=WORKSPACE_ID,
        dependency_path=requirements,
        storage=storage,
        register_function=register_function,
    )

    assert result["id"] == 1

    storage.upload_file.assert_any_call(
        script,
        register_function.call_args.kwargs["script_storage_key"],
    )

    storage.upload_file.assert_any_call(
        requirements,
        register_function.call_args.kwargs["dependency_storage_key"],
    )

    assert register_function.call_args.kwargs["workspace_id"] == WORKSPACE_ID

    register_function.assert_called_once()


def test_register_pipeline_invalid_script(tmp_path):
    """Test rejection of files that are not Python scripts."""

    invalid_script = tmp_path / "pipeline.txt"
    invalid_script.write_text("invalid", encoding="utf-8")

    with pytest.raises(ValueError, match="must have a .py extension"):
        register_pipeline_with_files(
            pipeline_name="Invalid ETL",
            script_path=invalid_script,
            workspace_id=WORKSPACE_ID,
            storage=MagicMock(),
            register_function=MagicMock(),
        )


def test_register_pipeline_rolls_back_storage_on_failure(tmp_path):
    """Test stored files are deleted if database registration fails."""

    script = tmp_path / "pipeline.py"
    script.write_text("print('Hello DataPulse')", encoding="utf-8")

    storage = MagicMock()
    register_function = MagicMock(
        side_effect=RuntimeError("Database registration failed")
    )

    with pytest.raises(RuntimeError, match="Database registration failed"):
        register_pipeline_with_files(
            pipeline_name="Failed ETL",
            script_path=script,
            workspace_id=WORKSPACE_ID,
            storage=storage,
            register_function=register_function,
        )

    storage.upload_file.assert_called_once()
    storage.delete_file.assert_called_once_with(
        register_function.call_args.kwargs["script_storage_key"]
    )


def test_register_pipeline_dependency_upload_failure(tmp_path):
    """Test cleanup when dependency upload fails."""

    script = tmp_path / "pipeline.py"
    script.write_text("print('Hello')", encoding="utf-8")

    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pandas", encoding="utf-8")

    storage = MagicMock()
    storage.upload_file.side_effect = [None, RuntimeError("Upload failed")]

    with pytest.raises(RuntimeError, match="Upload failed"):
        register_pipeline_with_files(
            pipeline_name="Failed ETL",
            script_path=script,
            workspace_id=WORKSPACE_ID,
            dependency_path=requirements,
            storage=storage,
            register_function=MagicMock(),
        )

    script_key = storage.upload_file.call_args_list[0].args[1]
    storage.delete_file.assert_called_once_with(script_key)


def test_register_pipeline_invalid_dependency_filename(tmp_path):
    """Test rejection of incorrectly named dependency files."""

    script = tmp_path / "pipeline.py"
    script.write_text("print('Hello')", encoding="utf-8")

    dependencies = tmp_path / "packages.txt"
    dependencies.write_text("pandas", encoding="utf-8")

    with pytest.raises(ValueError, match="requirements.txt"):
        register_pipeline_with_files(
            pipeline_name="Invalid ETL",
            script_path=script,
            workspace_id=WORKSPACE_ID,
            dependency_path=dependencies,
            storage=MagicMock(),
            register_function=MagicMock(),
        )


def test_register_pipeline_missing_script(tmp_path):
    """Test rejection of a missing pipeline script."""

    with pytest.raises(FileNotFoundError, match="Pipeline script not found"):
        register_pipeline_with_files(
            pipeline_name="Missing ETL",
            script_path=tmp_path / "missing.py",
            workspace_id=WORKSPACE_ID,
            storage=MagicMock(),
            register_function=MagicMock(),
        )


def test_register_pipeline_real_storage_rollback(tmp_path):
    """Verify uploaded files are deleted when database registration fails."""

    storage_directory = tmp_path / "datapulse_storage"
    storage = LocalStorage(base_directory=str(storage_directory))

    script = tmp_path / "pipeline.py"
    script.write_text(
        "print('Hello DataPulse')",
        encoding="utf-8",
    )

    requirements = tmp_path / "requirements.txt"
    requirements.write_text("pandas", encoding="utf-8")

    def failing_registration(**kwargs):
        raise RuntimeError("Simulated database failure")

    with pytest.raises(RuntimeError, match="Simulated database failure"):
        register_pipeline_with_files(
            pipeline_name="Rollback Integration Test",
            script_path=script,
            workspace_id=WORKSPACE_ID,
            dependency_path=requirements,
            storage=storage,
            register_function=failing_registration,
        )

    assert not list(storage_directory.rglob("pipeline.py"))
    assert not list(storage_directory.rglob("requirements.txt"))
