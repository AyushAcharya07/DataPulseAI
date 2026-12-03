import shutil
from pathlib import Path


class LocalStorage:
    """Manage file storage using the local filesystem."""

    def __init__(self, base_directory="datapulse_storage"):
        self.base_directory = Path(base_directory).resolve()
        self.base_directory.mkdir(parents=True, exist_ok=True)

    def upload_file(self, source_path, storage_key):
        """Copy a file into local storage."""

        source = Path(source_path)

        if not source.is_file():
            raise FileNotFoundError(f"Source file not found: {source_path}")

        destination = self._resolve_path(storage_key)
        destination.parent.mkdir(parents=True, exist_ok=True)

        shutil.copy2(source, destination)

        return storage_key

    def download_file(self, storage_key, destination_path):
        """Copy a stored file to the requested destination."""

        source = self._resolve_path(storage_key)

        if not source.is_file():
            raise FileNotFoundError(f"Stored file not found: {storage_key}")

        destination = Path(destination_path)
        destination.parent.mkdir(parents=True, exist_ok=True)

        shutil.copy2(source, destination)

        return destination

    def delete_file(self, storage_key):
        """Delete a stored file."""

        file_path = self._resolve_path(storage_key)

        if not file_path.is_file():
            return False

        file_path.unlink()
        return True

    def file_exists(self, storage_key):
        """Check whether a stored file exists."""

        return self._resolve_path(storage_key).is_file()

    def _resolve_path(self, storage_key):
        """Resolve a storage key safely within the storage directory."""

        key_path = Path(storage_key)

        if key_path.is_absolute():
            raise ValueError("Absolute storage paths are not allowed.")

        resolved_path = (self.base_directory / key_path).resolve()

        if not resolved_path.is_relative_to(self.base_directory):
            raise ValueError("Storage key escapes the storage directory.")

        return resolved_path
