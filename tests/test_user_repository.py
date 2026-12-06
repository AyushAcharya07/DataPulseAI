from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest

from datapulse.db import user_repository


@pytest.fixture
def mock_user_connection():
    with patch("datapulse.db.user_repository.get_db_connection") as mock_get_connection:
        connection = MagicMock()
        cursor = MagicMock()

        connection.cursor.return_value.__enter__.return_value = cursor
        mock_get_connection.return_value = connection

        yield connection, cursor


def test_create_user_success(mock_user_connection):
    connection, cursor = mock_user_connection

    expected_user = {
        "user_id": uuid4(),
        "full_name": "Ayush Acharya",
        "email": "ayush@example.com",
        "is_active": True,
    }

    cursor.fetchone.return_value = expected_user

    result = user_repository.create_user(
        full_name=" Ayush Acharya ",
        email=" AYUSH@EXAMPLE.COM ",
        password_hash="$argon2id$test-hash",
    )

    assert result == expected_user

    query, params = cursor.execute.call_args.args

    assert "INSERT INTO users" in query
    assert params == (
        "Ayush Acharya",
        "ayush@example.com",
        "$argon2id$test-hash",
    )

    connection.commit.assert_called_once()
    connection.close.assert_called_once()


def test_create_user_rejects_empty_name():
    with pytest.raises(ValueError, match="Full name is required"):
        user_repository.create_user(
            full_name=" ",
            email="ayush@example.com",
            password_hash="test-hash",
        )


def test_create_user_rejects_long_name():
    with pytest.raises(ValueError, match="120 characters"):
        user_repository.create_user(
            full_name="A" * 121,
            email="ayush@example.com",
            password_hash="test-hash",
        )


def test_create_user_rejects_empty_password_hash():
    with pytest.raises(ValueError, match="Password hash is required"):
        user_repository.create_user(
            full_name="Ayush Acharya",
            email="ayush@example.com",
            password_hash=" ",
        )


def test_create_user_rejects_invalid_email():
    with pytest.raises(ValueError, match="email address is required"):
        user_repository.create_user(
            full_name="Ayush Acharya",
            email=" ",
            password_hash="test-hash",
        )


def test_create_user_rolls_back_on_database_error(mock_user_connection):
    connection, cursor = mock_user_connection

    cursor.execute.side_effect = RuntimeError("Database error")

    with pytest.raises(RuntimeError, match="Database error"):
        user_repository.create_user(
            full_name="Ayush Acharya",
            email="ayush@example.com",
            password_hash="test-hash",
        )

    connection.rollback.assert_called_once()
    connection.close.assert_called_once()
    connection.commit.assert_not_called()


def test_get_user_by_email_success(mock_user_connection):
    connection, cursor = mock_user_connection

    expected_user = {
        "user_id": uuid4(),
        "email": "ayush@example.com",
        "password_hash": "$argon2id$test-hash",
        "is_active": True,
    }

    cursor.fetchone.return_value = expected_user

    result = user_repository.get_user_by_email(" AYUSH@EXAMPLE.COM ")

    assert result == expected_user

    query, params = cursor.execute.call_args.args

    assert "password_hash" in query
    assert params == ("ayush@example.com",)

    connection.close.assert_called_once()


def test_get_user_by_email_not_found(mock_user_connection):
    connection, cursor = mock_user_connection
    cursor.fetchone.return_value = None

    result = user_repository.get_user_by_email("unknown@example.com")

    assert result is None
    connection.close.assert_called_once()


def test_get_user_by_id_success(mock_user_connection):
    connection, cursor = mock_user_connection

    user_id = uuid4()

    expected_user = {
        "user_id": user_id,
        "full_name": "Ayush Acharya",
        "email": "ayush@example.com",
    }

    cursor.fetchone.return_value = expected_user

    result = user_repository.get_user_by_id(str(user_id))

    assert result == expected_user

    query, params = cursor.execute.call_args.args

    assert "password_hash" not in query
    assert params == (user_id,)

    connection.close.assert_called_once()


def test_get_user_by_id_not_found(mock_user_connection):
    connection, cursor = mock_user_connection
    cursor.fetchone.return_value = None

    result = user_repository.get_user_by_id(uuid4())

    assert result is None
    connection.close.assert_called_once()


def test_get_user_by_id_rejects_invalid_uuid():
    with pytest.raises(ValueError):
        user_repository.get_user_by_id("not-a-valid-uuid")


def test_email_exists_true(mock_user_connection):
    connection, cursor = mock_user_connection
    cursor.fetchone.return_value = (True,)

    result = user_repository.email_exists(" AYUSH@EXAMPLE.COM ")

    assert result is True
    assert cursor.execute.call_args.args[1] == ("ayush@example.com",)

    connection.close.assert_called_once()


def test_email_exists_false(mock_user_connection):
    connection, cursor = mock_user_connection
    cursor.fetchone.return_value = (False,)

    result = user_repository.email_exists("unknown@example.com")

    assert result is False
    connection.close.assert_called_once()
