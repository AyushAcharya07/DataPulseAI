from datetime import UTC, datetime, timedelta
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from datapulse.db import session_repository

VALID_TOKEN_HASH = "a" * 64


@pytest.fixture
def mock_session_connection():
    with patch(
        "datapulse.db.session_repository.get_db_connection"
    ) as mock_get_connection:
        connection = MagicMock()
        cursor = MagicMock()

        connection.cursor.return_value.__enter__.return_value = cursor
        mock_get_connection.return_value = connection

        yield connection, cursor


def test_create_session_success(mock_session_connection):
    connection, cursor = mock_session_connection

    user_id = uuid4()
    session_id = uuid4()
    expires_at = datetime.now(UTC) + timedelta(days=7)

    expected_session = {
        "session_id": session_id,
        "user_id": user_id,
        "refresh_token_hash": VALID_TOKEN_HASH,
    }

    cursor.fetchone.return_value = expected_session

    result = session_repository.create_session(
        user_id=user_id,
        refresh_token_hash=VALID_TOKEN_HASH,
        expires_at=expires_at,
        user_agent="Test Browser",
        ip_address="127.0.0.1",
    )

    assert result == expected_session

    query, params = cursor.execute.call_args.args

    assert "INSERT INTO user_sessions" in query
    assert params == (
        user_id,
        VALID_TOKEN_HASH,
        expires_at,
        "Test Browser",
        "127.0.0.1",
    )

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_create_session_rejects_invalid_token_hash():
    with pytest.raises(ValueError, match="SHA-256 token hash"):
        session_repository.create_session(
            user_id=uuid4(),
            refresh_token_hash="invalid",
            expires_at=datetime.now(UTC) + timedelta(days=7),
        )


def test_create_session_rejects_expired_datetime():
    with pytest.raises(ValueError, match="future"):
        session_repository.create_session(
            user_id=uuid4(),
            refresh_token_hash=VALID_TOKEN_HASH,
            expires_at=datetime.now(UTC) - timedelta(minutes=1),
        )


def test_create_session_rejects_naive_datetime():
    with pytest.raises(ValueError, match="timezone-aware"):
        session_repository.create_session(
            user_id=uuid4(),
            refresh_token_hash=VALID_TOKEN_HASH,
            expires_at=datetime.now() + timedelta(days=7),
        )


def test_create_session_rolls_back_on_database_error(
    mock_session_connection,
):
    connection, cursor = mock_session_connection

    cursor.execute.side_effect = RuntimeError("Database error")

    with pytest.raises(RuntimeError, match="Database error"):
        session_repository.create_session(
            user_id=uuid4(),
            refresh_token_hash=VALID_TOKEN_HASH,
            expires_at=datetime.now(UTC) + timedelta(days=7),
        )

    connection.rollback.assert_called_once()
    connection.commit.assert_not_called()
    connection.close.assert_called_once()


def test_get_active_session_by_token_hash(
    mock_session_connection,
):
    connection, cursor = mock_session_connection

    expected_session = {
        "session_id": uuid4(),
        "user_id": uuid4(),
        "refresh_token_hash": VALID_TOKEN_HASH,
    }

    cursor.fetchone.return_value = expected_session

    result = session_repository.get_active_session_by_token_hash(VALID_TOKEN_HASH)

    assert result == expected_session

    query, params = cursor.execute.call_args.args

    assert "revoked_at IS NULL" in query
    assert "expires_at > CURRENT_TIMESTAMP" in query
    assert params == (VALID_TOKEN_HASH,)

    connection.close.assert_called_once()


def test_get_active_session_returns_none(
    mock_session_connection,
):
    connection, cursor = mock_session_connection
    cursor.fetchone.return_value = None

    result = session_repository.get_active_session_by_token_hash(VALID_TOKEN_HASH)

    assert result is None
    connection.close.assert_called_once()


def test_get_active_session_rejects_invalid_hash():
    with pytest.raises(ValueError):
        session_repository.get_active_session_by_token_hash("invalid")


def test_update_session_last_used_success(
    mock_session_connection,
):
    connection, cursor = mock_session_connection

    session_id = uuid4()
    cursor.fetchone.return_value = (session_id,)

    result = session_repository.update_session_last_used(session_id)

    assert result is True

    query, params = cursor.execute.call_args.args

    assert "last_used_at = CURRENT_TIMESTAMP" in query
    assert params == (session_id,)

    connection.commit.assert_called_once()


def test_update_session_last_used_not_found(
    mock_session_connection,
):
    connection, cursor = mock_session_connection
    cursor.fetchone.return_value = None

    result = session_repository.update_session_last_used(uuid4())

    assert result is False
    connection.commit.assert_called_once()


def test_revoke_session_by_id_success(
    mock_session_connection,
):
    connection, cursor = mock_session_connection

    session_id = uuid4()
    cursor.fetchone.return_value = (session_id,)

    result = session_repository.revoke_session_by_id(session_id)

    assert result is True

    query, params = cursor.execute.call_args.args

    assert "revoked_at = CURRENT_TIMESTAMP" in query
    assert params == (session_id,)

    connection.commit.assert_called_once()


def test_revoke_session_by_id_already_revoked(
    mock_session_connection,
):
    connection, cursor = mock_session_connection
    cursor.fetchone.return_value = None

    result = session_repository.revoke_session_by_id(uuid4())

    assert result is False


def test_revoke_session_by_token_hash_success(
    mock_session_connection,
):
    connection, cursor = mock_session_connection
    cursor.fetchone.return_value = (uuid4(),)

    result = session_repository.revoke_session_by_token_hash(VALID_TOKEN_HASH)

    assert result is True

    query, params = cursor.execute.call_args.args

    assert "refresh_token_hash = %s" in query
    assert params == (VALID_TOKEN_HASH,)


def test_revoke_session_by_token_hash_rejects_invalid_hash():
    with pytest.raises(ValueError):
        session_repository.revoke_session_by_token_hash("invalid")


def test_revoke_all_user_sessions(mock_session_connection):
    connection, cursor = mock_session_connection

    cursor.fetchall.return_value = [
        (uuid4(),),
        (uuid4(),),
        (uuid4(),),
    ]

    result = session_repository.revoke_all_user_sessions(uuid4())

    assert result == 3
    connection.commit.assert_called_once()

    query, params = cursor.execute.call_args.args

    assert "UPDATE user_sessions" in query
    assert "user_id = %s" in query
    assert params[0] is not None


def test_revoke_all_user_sessions_when_none_exist(
    mock_session_connection,
):
    connection, cursor = mock_session_connection
    cursor.fetchall.return_value = []

    result = session_repository.revoke_all_user_sessions(uuid4())

    assert result == 0
    connection.commit.assert_called_once()


def test_revoke_all_user_sessions_rejects_invalid_uuid():
    with pytest.raises(ValueError):
        session_repository.revoke_all_user_sessions("invalid-user-id")
