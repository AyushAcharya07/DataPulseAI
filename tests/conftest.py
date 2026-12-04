from unittest.mock import MagicMock, patch

import pytest

import pipeline_jobs.sales_pipeline as sales_pipeline


@pytest.fixture
def output_file(tmp_path, monkeypatch):
    """Redirect pipeline output to a temporary directory."""

    file_path = tmp_path / "processed_sales.csv"

    monkeypatch.setattr(
        sales_pipeline,
        "OUTPUT_FILE",
        file_path,
    )

    return file_path


@pytest.fixture
def create_sales_csv(tmp_path):
    """Factory fixture for creating temporary sales CSV files."""

    def _create(filename, content):
        csv_file = tmp_path / filename
        csv_file.write_text(content, encoding="utf-8")
        return csv_file

    return _create


@pytest.fixture
def mock_db_connection():
    """Provide a mocked PostgreSQL connection."""

    with patch(
        "datapulse.db.pipeline_repository.get_db_connection"
    ) as mock_get_connection:
        connection = MagicMock()
        mock_get_connection.return_value = connection

        yield connection
