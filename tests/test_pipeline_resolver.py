from uuid import uuid4

import pytest

from datapulse.execution import pipeline_resolver
from datapulse.execution.pipeline_resolver import PipelineResolver
from datapulse.storage.local_storage import LocalStorage


def test_resolve_pipeline_successfully(tmp_path, monkeypatch):
    pipeline_id = uuid4()

    # Create source artifacts
    source_directory = tmp_path / "source"
    source_directory.mkdir()

    script_source = source_directory / "customer_pipeline.py"
    script_source.write_text("print('Customer ETL')", encoding="utf-8")

    requirements_source = source_directory / "requirements.txt"
    requirements_source.write_text("pandas\n", encoding="utf-8")

    # Store pipeline artifacts
    storage = LocalStorage(tmp_path / "storage")

    script_key = "pipelines/customer_etl/customer_pipeline.py"
    requirements_key = "pipelines/customer_etl/requirements.txt"

    storage.upload_file(script_source, script_key)
    storage.upload_file(requirements_source, requirements_key)

    # Mock registry lookup
    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
        "script_storage_key": script_key,
        "dependency_storage_key": requirements_key,
        "configuration": {"input_format": "csv"},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=storage,
        workspace_directory=tmp_path / "workspaces",
    )

    # Resolve pipeline
    resolved = resolver.resolve_pipeline(pipeline_id)

    # Verify resolved metadata and files
    assert resolved["pipeline_id"] == pipeline_id
    assert resolved["pipeline_name"] == "Customer ETL"
    assert resolved["configuration"] == {"input_format": "csv"}

    assert resolved["script_path"].is_file()
    assert resolved["dependency_path"].is_file()

    assert (
        resolved["script_path"].read_text(encoding="utf-8") == "print('Customer ETL')"
    )

    assert resolved["dependency_path"].read_text(encoding="utf-8") == "pandas\n"

    assert resolved["workspace_path"].is_dir()


def test_resolve_pipeline_without_dependencies(tmp_path, monkeypatch):
    pipeline_id = uuid4()

    source_script = tmp_path / "customer_pipeline.py"
    source_script.write_text("print('Hello')", encoding="utf-8")

    storage = LocalStorage(tmp_path / "storage")

    script_key = "pipelines/customer_etl/customer_pipeline.py"
    storage.upload_file(source_script, script_key)

    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
        "script_storage_key": script_key,
        "dependency_storage_key": None,
        "configuration": {},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=storage,
        workspace_directory=tmp_path / "workspaces",
    )

    resolved = resolver.resolve_pipeline(pipeline_id)

    assert resolved["script_path"].is_file()
    assert resolved["dependency_path"] is None
    assert resolved["configuration"] == {}
    assert resolved["workspace_path"].is_dir()


def test_resolve_pipeline_not_found(tmp_path, monkeypatch):
    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda pipeline_id: None,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(LookupError, match="Pipeline not found"):
        resolver.resolve_pipeline(uuid4())


def test_resolve_inactive_pipeline(tmp_path, monkeypatch):
    pipeline_id = uuid4()

    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "INACTIVE",
        "script_storage_key": "pipelines/customer_etl/customer_pipeline.py",
        "dependency_storage_key": None,
        "configuration": {},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(RuntimeError, match="inactive pipeline"):
        resolver.resolve_pipeline(pipeline_id)


def test_resolve_pipeline_without_script_key(tmp_path, monkeypatch):
    pipeline_id = uuid4()

    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
        "script_storage_key": None,
        "dependency_storage_key": None,
        "configuration": {},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(
        ValueError,
        match="does not have a script storage key",
    ):
        resolver.resolve_pipeline(pipeline_id)


def test_resolve_pipeline_with_missing_stored_script(tmp_path, monkeypatch):
    pipeline_id = uuid4()

    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
        "script_storage_key": "pipelines/customer_etl/customer_pipeline.py",
        "dependency_storage_key": None,
        "configuration": {},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(FileNotFoundError, match="Stored file not found"):
        resolver.resolve_pipeline(pipeline_id)

    pipeline_workspace = tmp_path / "workspaces" / str(pipeline_id)

    assert not pipeline_workspace.exists()


def test_cleanup_resolved_workspace(tmp_path, monkeypatch):
    pipeline_id = uuid4()

    source_script = tmp_path / "customer_pipeline.py"
    source_script.write_text("print('Hello')", encoding="utf-8")

    storage = LocalStorage(tmp_path / "storage")
    script_key = "pipelines/customer_etl/customer_pipeline.py"
    storage.upload_file(source_script, script_key)

    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "ACTIVE",
        "script_storage_key": script_key,
        "dependency_storage_key": None,
        "configuration": {},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=storage,
        workspace_directory=tmp_path / "workspaces",
    )

    resolved = resolver.resolve_pipeline(pipeline_id)

    workspace = resolved["workspace_path"]

    assert workspace.exists()

    result = resolver.cleanup_workspace(resolved)

    assert result is True
    assert not workspace.exists()


def test_cleanup_rejects_workspace_root(tmp_path):
    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    resolved = {
        "workspace_path": resolver.workspace_directory,
    }

    with pytest.raises(ValueError, match="outside the workspace directory"):
        resolver.cleanup_workspace(resolved)

    assert resolver.workspace_directory.exists()
