from datetime import UTC, datetime
from unittest.mock import MagicMock, patch
from uuid import uuid4

import pytest
from psycopg.errors import UniqueViolation

from datapulse.services import auth_service


@pytest.fixture
def mock_auth_connection():
    with patch(
        "datapulse.services.auth_service.get_db_connection"
    ) as mock_get_connection:
        connection = MagicMock()
        mock_get_connection.return_value = connection
        yield connection


@pytest.fixture
def sample_user():
    return {
        "user_id": uuid4(),
        "full_name": "Ayush Acharya",
        "email": "ayush@example.com",
        "is_active": True,
        "email_verified_at": None,
        "created_at": datetime.now(UTC),
        "updated_at": datetime.now(UTC),
    }


@pytest.fixture
def sample_workspace():
    return {
        "membership_id": uuid4(),
        "workspace_id": uuid4(),
        "user_id": uuid4(),
        "role": "OWNER",
        "workspace_name": "DataPulse Workspace",
        "is_initial_workspace": True,
    }


@pytest.fixture
def sample_tokens():
    return {
        "access_token": "test-access-token",
        "refresh_token": "test-refresh-token",
        "token_type": "bearer",
    }


# -------------------------------------------------------------------
# Registration tests
# -------------------------------------------------------------------


def test_register_user_success(
    mock_auth_connection,
    sample_user,
    sample_workspace,
    sample_tokens,
):
    with (
        patch.object(
            auth_service,
            "hash_password",
            return_value="argon2-test-hash",
        ) as mock_hash,
        patch.object(
            auth_service.user_repository,
            "create_user",
            return_value=sample_user,
        ) as mock_create_user,
        patch.object(
            auth_service.workspace_repository,
            "assign_workspace_for_new_user",
            return_value=sample_workspace,
        ) as mock_assign_workspace,
        patch.object(
            auth_service,
            "_create_session_tokens",
            return_value=sample_tokens,
        ) as mock_create_tokens,
    ):
        result = auth_service.register_user(
            full_name="Ayush Acharya",
            email="ayush@example.com",
            password="StrongPassword123!",
            user_agent="Test Browser",
            ip_address="127.0.0.1",
        )

    mock_hash.assert_called_once_with("StrongPassword123!")

    mock_create_user.assert_called_once_with(
        full_name="Ayush Acharya",
        email="ayush@example.com",
        password_hash="argon2-test-hash",
        connection=mock_auth_connection,
    )

    mock_assign_workspace.assert_called_once_with(
        user_id=sample_user["user_id"],
        full_name=sample_user["full_name"],
        connection=mock_auth_connection,
    )

    mock_create_tokens.assert_called_once_with(
        user_id=str(sample_user["user_id"]),
        connection=mock_auth_connection,
        user_agent="Test Browser",
        ip_address="127.0.0.1",
    )

    assert result == {
        "user": sample_user,
        "workspace": sample_workspace,
        "tokens": sample_tokens,
    }

    mock_auth_connection.commit.assert_called_once()
    mock_auth_connection.rollback.assert_not_called()
    mock_auth_connection.close.assert_called_once()


def test_register_user_rejects_short_password():
    with pytest.raises(
        ValueError,
        match="at least 12 characters",
    ):
        auth_service.register_user(
            full_name="Ayush Acharya",
            email="ayush@example.com",
            password="short",
        )


def test_register_user_rejects_long_password():
    with pytest.raises(
        ValueError,
        match="128 characters",
    ):
        auth_service.register_user(
            full_name="Ayush Acharya",
            email="ayush@example.com",
            password="A" * 129,
        )


def test_register_user_duplicate_email(
    mock_auth_connection,
):
    with (
        patch.object(
            auth_service,
            "hash_password",
            return_value="argon2-test-hash",
        ),
        patch.object(
            auth_service.user_repository,
            "create_user",
            side_effect=UniqueViolation("duplicate email"),
        ),
    ):
        with pytest.raises(
            auth_service.EmailAlreadyRegisteredError,
            match="already exists",
        ):
            auth_service.register_user(
                full_name="Ayush Acharya",
                email="ayush@example.com",
                password="StrongPassword123!",
            )

    mock_auth_connection.rollback.assert_called_once()
    mock_auth_connection.commit.assert_not_called()
    mock_auth_connection.close.assert_called_once()


def test_register_user_rolls_back_if_workspace_assignment_fails(
    mock_auth_connection,
    sample_user,
):
    with (
        patch.object(
            auth_service,
            "hash_password",
            return_value="argon2-test-hash",
        ),
        patch.object(
            auth_service.user_repository,
            "create_user",
            return_value=sample_user,
        ),
        patch.object(
            auth_service.workspace_repository,
            "assign_workspace_for_new_user",
            side_effect=RuntimeError("Workspace assignment failed"),
        ),
    ):
        with pytest.raises(
            RuntimeError,
            match="Workspace assignment failed",
        ):
            auth_service.register_user(
                full_name="Ayush Acharya",
                email="ayush@example.com",
                password="StrongPassword123!",
            )

    mock_auth_connection.rollback.assert_called_once()
    mock_auth_connection.commit.assert_not_called()
    mock_auth_connection.close.assert_called_once()


# -------------------------------------------------------------------
# Login tests
# -------------------------------------------------------------------


def test_authenticate_user_success(
    mock_auth_connection,
    sample_user,
    sample_tokens,
):
    with (
        patch.object(
            auth_service.user_repository,
            "get_user_by_email",
            return_value={
                **sample_user,
                "password_hash": "argon2-test-hash",
            },
        ) as mock_get_user,
        patch.object(
            auth_service,
            "verify_password",
            return_value=True,
        ) as mock_verify,
        patch.object(
            auth_service,
            "_create_session_tokens",
            return_value=sample_tokens,
        ),
        patch.object(
            auth_service.user_repository,
            "get_user_by_id",
            return_value=sample_user,
        ),
        patch.object(
            auth_service.workspace_repository,
            "get_user_workspaces",
            return_value=[{"workspace_id": uuid4(), "role": "OWNER"}],
        ) as mock_get_workspaces,
    ):
        result = auth_service.authenticate_user(
            email="ayush@example.com",
            password="StrongPassword123!",
            user_agent="Test Browser",
            ip_address="127.0.0.1",
        )

    mock_get_user.assert_called_once_with("ayush@example.com")
    mock_verify.assert_called_once_with(
        "StrongPassword123!",
        "argon2-test-hash",
    )

    mock_get_workspaces.assert_called_once_with(
        sample_user["user_id"],
        connection=mock_auth_connection,
    )

    assert result["user"] == sample_user
    assert result["tokens"] == sample_tokens
    assert len(result["workspaces"]) == 1

    mock_auth_connection.commit.assert_called_once()
    mock_auth_connection.rollback.assert_not_called()
    mock_auth_connection.close.assert_called_once()


def test_authenticate_user_rejects_missing_user():
    with patch.object(
        auth_service.user_repository,
        "get_user_by_email",
        return_value=None,
    ):
        with pytest.raises(
            auth_service.InvalidCredentialsError,
            match="Invalid email or password",
        ):
            auth_service.authenticate_user(
                email="unknown@example.com",
                password="StrongPassword123!",
            )


def test_authenticate_user_rejects_invalid_password(
    sample_user,
):
    user = {
        **sample_user,
        "password_hash": "argon2-test-hash",
    }

    with (
        patch.object(
            auth_service.user_repository,
            "get_user_by_email",
            return_value=user,
        ),
        patch.object(
            auth_service,
            "verify_password",
            return_value=False,
        ),
    ):
        with pytest.raises(
            auth_service.InvalidCredentialsError,
            match="Invalid email or password",
        ):
            auth_service.authenticate_user(
                email="ayush@example.com",
                password="WrongPassword123!",
            )


def test_authenticate_user_rejects_inactive_account(
    sample_user,
):
    user = {
        **sample_user,
        "password_hash": "argon2-test-hash",
        "is_active": False,
    }

    with (
        patch.object(
            auth_service.user_repository,
            "get_user_by_email",
            return_value=user,
        ),
        patch.object(
            auth_service,
            "verify_password",
            return_value=True,
        ),
    ):
        with pytest.raises(
            auth_service.InactiveAccountError,
            match="inactive",
        ):
            auth_service.authenticate_user(
                email="ayush@example.com",
                password="StrongPassword123!",
            )


def test_authenticate_user_rejects_empty_password():
    with pytest.raises(auth_service.InvalidCredentialsError):
        auth_service.authenticate_user(
            email="ayush@example.com",
            password="",
        )


# -------------------------------------------------------------------
# Refresh-token tests
# -------------------------------------------------------------------


def test_refresh_session_success(
    mock_auth_connection,
    sample_user,
    sample_tokens,
):
    old_session = {
        "session_id": uuid4(),
        "user_id": sample_user["user_id"],
        "refresh_token_hash": "a" * 64,
    }

    with (
        patch.object(
            auth_service.session_repository,
            "get_active_session_by_token_hash",
            return_value=old_session,
        ) as mock_get_session,
        patch.object(
            auth_service.user_repository,
            "get_user_by_id",
            return_value=sample_user,
        ),
        patch.object(
            auth_service.session_repository,
            "revoke_session_by_id",
            return_value=True,
        ) as mock_revoke,
        patch.object(
            auth_service,
            "_create_session_tokens",
            return_value=sample_tokens,
        ) as mock_create_tokens,
    ):
        result = auth_service.refresh_session(
            refresh_token="old-refresh-token",
            user_agent="Test Browser",
            ip_address="127.0.0.1",
        )

    mock_get_session.assert_called_once()
    assert mock_get_session.call_args.kwargs["for_update"] is True
    assert mock_get_session.call_args.kwargs["connection"] is mock_auth_connection

    mock_revoke.assert_called_once_with(
        old_session["session_id"],
        connection=mock_auth_connection,
    )

    mock_create_tokens.assert_called_once_with(
        user_id=str(sample_user["user_id"]),
        connection=mock_auth_connection,
        user_agent="Test Browser",
        ip_address="127.0.0.1",
    )

    assert result == {
        "user": sample_user,
        "tokens": sample_tokens,
    }

    mock_auth_connection.commit.assert_called_once()
    mock_auth_connection.rollback.assert_not_called()
    mock_auth_connection.close.assert_called_once()


def test_refresh_session_rejects_invalid_token(
    mock_auth_connection,
):
    with patch.object(
        auth_service.session_repository,
        "get_active_session_by_token_hash",
        return_value=None,
    ):
        with pytest.raises(
            auth_service.InvalidRefreshTokenError,
            match="invalid, expired, or revoked",
        ):
            auth_service.refresh_session("invalid-refresh-token")

    mock_auth_connection.rollback.assert_called_once()
    mock_auth_connection.commit.assert_not_called()
    mock_auth_connection.close.assert_called_once()


def test_refresh_session_rejects_inactive_user(
    mock_auth_connection,
    sample_user,
):
    old_session = {
        "session_id": uuid4(),
        "user_id": sample_user["user_id"],
    }

    inactive_user = {
        **sample_user,
        "is_active": False,
    }

    with (
        patch.object(
            auth_service.session_repository,
            "get_active_session_by_token_hash",
            return_value=old_session,
        ),
        patch.object(
            auth_service.user_repository,
            "get_user_by_id",
            return_value=inactive_user,
        ),
        patch.object(
            auth_service.session_repository,
            "revoke_session_by_id",
        ) as mock_revoke,
    ):
        with pytest.raises(auth_service.InactiveAccountError):
            auth_service.refresh_session("old-refresh-token")

    mock_revoke.assert_called_once_with(
        old_session["session_id"],
        connection=mock_auth_connection,
    )

    mock_auth_connection.commit.assert_called_once()
    mock_auth_connection.close.assert_called_once()


# -------------------------------------------------------------------
# Logout tests
# -------------------------------------------------------------------


def test_logout_user_success():
    with patch.object(
        auth_service.session_repository,
        "revoke_session_by_token_hash",
        return_value=True,
    ) as mock_revoke:
        result = auth_service.logout_user("valid-refresh-token")

    assert result is True
    mock_revoke.assert_called_once()


def test_logout_user_rejects_empty_token():
    with patch.object(
        auth_service.session_repository,
        "revoke_session_by_token_hash",
    ) as mock_revoke:
        result = auth_service.logout_user("")

    assert result is False
    mock_revoke.assert_not_called()


# -------------------------------------------------------------------
# Current-user tests
# -------------------------------------------------------------------


def test_get_current_user_success(sample_user):
    claims = {"sub": str(sample_user["user_id"])}
    workspaces = [{"workspace_id": uuid4(), "role": "OWNER"}]

    with (
        patch.object(
            auth_service,
            "decode_access_token",
            return_value=claims,
        ),
        patch.object(
            auth_service.user_repository,
            "get_user_by_id",
            return_value=sample_user,
        ),
        patch.object(
            auth_service.workspace_repository,
            "get_user_workspaces",
            return_value=workspaces,
        ),
    ):
        result = auth_service.get_current_user("valid-access-token")

    assert result == {
        "user": sample_user,
        "workspaces": workspaces,
    }


def test_get_current_user_rejects_invalid_access_token():
    with patch.object(
        auth_service,
        "decode_access_token",
        return_value=None,
    ):
        with pytest.raises(auth_service.InvalidAccessTokenError):
            auth_service.get_current_user("invalid-access-token")


def test_get_current_user_rejects_inactive_account(
    sample_user,
):
    inactive_user = {
        **sample_user,
        "is_active": False,
    }

    with (
        patch.object(
            auth_service,
            "decode_access_token",
            return_value={"sub": str(sample_user["user_id"])},
        ),
        patch.object(
            auth_service.user_repository,
            "get_user_by_id",
            return_value=inactive_user,
        ),
    ):
        with pytest.raises(auth_service.InvalidAccessTokenError):
            auth_service.get_current_user("valid-access-token")


def test_get_current_user_rejects_missing_account():
    with (
        patch.object(
            auth_service,
            "decode_access_token",
            return_value={"sub": str(uuid4())},
        ),
        patch.object(
            auth_service.user_repository,
            "get_user_by_id",
            return_value=None,
        ),
    ):
        with pytest.raises(auth_service.InvalidAccessTokenError):
            auth_service.get_current_user("valid-access-token")
