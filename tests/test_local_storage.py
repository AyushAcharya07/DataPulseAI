import pytest

from datapulse.storage.local_storage import LocalStorage


def test_upload_file(tmp_path):
    """Test uploading a file into local storage."""

    storage = LocalStorage(tmp_path / "storage")

    source_file = tmp_path / "customer_pipeline.py"
    source_file.write_text(
        "print('Hello DataPulse')",
        encoding="utf-8",
    )

    storage_key = "pipelines/customer_etl/customer_pipeline.py"

    result = storage.upload_file(source_file, storage_key)

    stored_file = (
        tmp_path / "storage" / "pipelines" / "customer_etl" / "customer_pipeline.py"
    )

    assert result == storage_key
    assert stored_file.exists()
    assert stored_file.read_text(encoding="utf-8") == "print('Hello DataPulse')"


def test_download_file(tmp_path):
    """Test downloading a stored file."""

    storage = LocalStorage(tmp_path / "storage")

    storage_key = "pipelines/customer_etl/customer_pipeline.py"

    stored_file = (
        tmp_path / "storage" / "pipelines" / "customer_etl" / "customer_pipeline.py"
    )

    stored_file.parent.mkdir(parents=True)
    stored_file.write_text(
        "print('Hello DataPulse')",
        encoding="utf-8",
    )

    destination = tmp_path / "downloads" / "customer_pipeline.py"

    result = storage.download_file(storage_key, destination)

    assert result == destination
    assert destination.exists()
    assert destination.read_text(encoding="utf-8") == "print('Hello DataPulse')"


def test_delete_file(tmp_path):
    """Test deleting a stored file."""

    storage = LocalStorage(tmp_path / "storage")

    storage_key = "pipelines/customer_etl/customer_pipeline.py"

    stored_file = (
        tmp_path / "storage" / "pipelines" / "customer_etl" / "customer_pipeline.py"
    )

    stored_file.parent.mkdir(parents=True)
    stored_file.write_text("print('Hello DataPulse')", encoding="utf-8")

    result = storage.delete_file(storage_key)

    assert result is True
    assert not stored_file.exists()


def test_file_exists(tmp_path):
    """Test checking whether a stored file exists."""

    storage = LocalStorage(tmp_path / "storage")

    storage_key = "pipelines/customer_etl/customer_pipeline.py"

    stored_file = (
        tmp_path / "storage" / "pipelines" / "customer_etl" / "customer_pipeline.py"
    )

    stored_file.parent.mkdir(parents=True)
    stored_file.write_text("print('Hello DataPulse')", encoding="utf-8")

    assert storage.file_exists(storage_key) is True
    assert storage.file_exists("pipelines/unknown/missing.py") is False


def test_storage_path_traversal_rejected(tmp_path):
    """Test that storage keys cannot escape the storage directory."""

    storage = LocalStorage(tmp_path / "storage")

    malicious_key = "../../sensitive_file.txt"

    with pytest.raises(ValueError, match="escapes the storage directory"):
        storage.file_exists(malicious_key)
