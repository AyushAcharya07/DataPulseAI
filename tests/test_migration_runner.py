from unittest.mock import MagicMock, patch

import pytest

from datapulse.db.migration_runner import run_migrations


def test_run_migrations_applies_pending_migration(tmp_path):
    """Test applying a pending database migration."""

    migration_file = tmp_path / "001_test_migration.sql"
    migration_file.write_text(
        "ALTER TABLE test_table ADD COLUMN test_column INTEGER;",
        encoding="utf-8",
    )

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = None

    with (
        patch(
            "datapulse.db.migration_runner.get_db_connection",
            return_value=mock_connection,
        ),
        patch(
            "datapulse.db.migration_runner.MIGRATIONS_DIRECTORY",
            tmp_path,
        ),
    ):
        run_migrations()

    executed_queries = [item.args[0] for item in mock_cursor.execute.call_args_list]

    assert any(
        "ALTER TABLE test_table ADD COLUMN test_column INTEGER" in query
        for query in executed_queries
    )

    assert any("INSERT INTO schema_migrations" in query for query in executed_queries)

    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()


def test_run_migrations_skips_applied_migration(tmp_path):
    """Test skipping a migration that is already recorded."""

    migration_file = tmp_path / "001_test_migration.sql"
    migration_file.write_text(
        "ALTER TABLE test_table ADD COLUMN test_column INTEGER;",
        encoding="utf-8",
    )

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value
    mock_cursor.fetchone.return_value = (1,)

    with (
        patch(
            "datapulse.db.migration_runner.get_db_connection",
            return_value=mock_connection,
        ),
        patch(
            "datapulse.db.migration_runner.MIGRATIONS_DIRECTORY",
            tmp_path,
        ),
    ):
        run_migrations()

    executed_queries = [item.args[0] for item in mock_cursor.execute.call_args_list]

    assert not any("ALTER TABLE test_table" in query for query in executed_queries)

    assert not any(
        "INSERT INTO schema_migrations" in query for query in executed_queries
    )

    mock_connection.commit.assert_called_once()
    mock_connection.close.assert_called_once()


def test_run_migrations_rolls_back_on_failure(tmp_path):
    """Test rollback when a migration fails."""

    migration_file = tmp_path / "001_test_migration.sql"
    migration_file.write_text(
        "INVALID SQL STATEMENT;",
        encoding="utf-8",
    )

    mock_connection = MagicMock()
    mock_cursor = mock_connection.cursor.return_value.__enter__.return_value

    mock_cursor.fetchone.return_value = None
    mock_cursor.execute.side_effect = [
        None,
        None,
        None,
        RuntimeError("Migration failed"),
    ]

    with (
        patch(
            "datapulse.db.migration_runner.get_db_connection",
            return_value=mock_connection,
        ),
        patch(
            "datapulse.db.migration_runner.MIGRATIONS_DIRECTORY",
            tmp_path,
        ),
        pytest.raises(RuntimeError, match="Migration failed"),
    ):
        run_migrations()

    mock_connection.rollback.assert_called_once()
    mock_connection.commit.assert_not_called()
    mock_connection.close.assert_called_once()
