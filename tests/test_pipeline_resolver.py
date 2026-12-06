from uuid import uuid4

import pytest

from datapulse.execution import pipeline_resolver
from datapulse.execution.pipeline_resolver import PipelineResolver
from datapulse.storage.local_storage import LocalStorage


def test_resolve_pipeline_successfully(tmp_path, monkeypatch):
    pipeline_id = uuid4()
    workspace_id = uuid4()

    source_directory = tmp_path / "source"
    source_directory.mkdir()

    script_source = source_directory / "customer_pipeline.py"
    script_source.write_text("print('Customer ETL')", encoding="utf-8")

    requirements_source = source_directory / "requirements.txt"
    requirements_source.write_text("pandas\n", encoding="utf-8")

    storage = LocalStorage(tmp_path / "storage")

    script_key = "pipelines/customer_etl/customer_pipeline.py"
    requirements_key = "pipelines/customer_etl/requirements.txt"

    storage.upload_file(script_source, script_key)
    storage.upload_file(requirements_source, requirements_key)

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
        lambda requested_pipeline_id, requested_workspace_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=storage,
        workspace_directory=tmp_path / "workspaces",
    )

    resolved = resolver.resolve_pipeline(pipeline_id, workspace_id)

    assert resolved["pipeline_id"] == pipeline_id
    assert resolved["workspace_id"] == workspace_id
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
    workspace_id = uuid4()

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
        lambda requested_pipeline_id, requested_workspace_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=storage,
        workspace_directory=tmp_path / "workspaces",
    )

    resolved = resolver.resolve_pipeline(pipeline_id, workspace_id)

    assert resolved["script_path"].is_file()
    assert resolved["dependency_path"] is None
    assert resolved["configuration"] == {}
    assert resolved["workspace_id"] == workspace_id
    assert resolved["workspace_path"].is_dir()


def test_resolve_pipeline_not_found(tmp_path, monkeypatch):
    pipeline_id = uuid4()
    workspace_id = uuid4()

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_pipeline_id, requested_workspace_id: None,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(LookupError, match="Pipeline not found"):
        resolver.resolve_pipeline(pipeline_id, workspace_id)


def test_resolve_pipeline_rejects_pipeline_from_another_workspace(
    tmp_path,
    monkeypatch,
):
    pipeline_id = uuid4()
    requested_workspace_id = uuid4()
    actual_workspace_id = uuid4()

    lookup_calls = []

    def workspace_scoped_lookup(requested_pipeline, requested_workspace):
        lookup_calls.append((requested_pipeline, requested_workspace))

        if requested_workspace != actual_workspace_id:
            return None

        return {
            "pipeline_id": pipeline_id,
            "pipeline_name": "Customer ETL",
            "status": "ACTIVE",
            "script_storage_key": "pipelines/customer_etl/pipeline.py",
            "dependency_storage_key": None,
            "configuration": {},
        }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        workspace_scoped_lookup,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(LookupError, match="Pipeline not found"):
        resolver.resolve_pipeline(
            pipeline_id,
            requested_workspace_id,
        )

    assert lookup_calls == [(pipeline_id, requested_workspace_id)]


def test_resolve_inactive_pipeline(tmp_path, monkeypatch):
    pipeline_id = uuid4()
    workspace_id = uuid4()

    pipeline = {
        "pipeline_id": pipeline_id,
        "pipeline_name": "Customer ETL",
        "status": "INACTIVE",
        "script_storage_key": "pipelines/customer_etl/pipeline.py",
        "dependency_storage_key": None,
        "configuration": {},
    }

    monkeypatch.setattr(
        pipeline_resolver,
        "get_pipeline_by_id",
        lambda requested_pipeline_id, requested_workspace_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(RuntimeError, match="inactive"):
        resolver.resolve_pipeline(pipeline_id, workspace_id)


def test_resolve_pipeline_without_script_storage_key(
    tmp_path,
    monkeypatch,
):
    pipeline_id = uuid4()
    workspace_id = uuid4()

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
        lambda requested_pipeline_id, requested_workspace_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(RuntimeError, match="storage key is missing"):
        resolver.resolve_pipeline(pipeline_id, workspace_id)


def test_resolve_pipeline_with_missing_stored_script(
    tmp_path,
    monkeypatch,
):
    pipeline_id = uuid4()
    workspace_id = uuid4()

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
        lambda requested_pipeline_id, requested_workspace_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=LocalStorage(tmp_path / "storage"),
        workspace_directory=tmp_path / "workspaces",
    )

    with pytest.raises(FileNotFoundError, match="Stored file not found"):
        resolver.resolve_pipeline(pipeline_id, workspace_id)

    pipeline_workspace = tmp_path / "workspaces" / str(pipeline_id)
    assert not pipeline_workspace.exists()


def test_cleanup_resolved_workspace(tmp_path, monkeypatch):
    pipeline_id = uuid4()
    workspace_id = uuid4()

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
        lambda requested_pipeline_id, requested_workspace_id: pipeline,
    )

    resolver = PipelineResolver(
        storage=storage,
        workspace_directory=tmp_path / "workspaces",
    )

    resolved = resolver.resolve_pipeline(pipeline_id, workspace_id)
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
