from datetime import UTC, datetime, timedelta

from psycopg import Connection, errors

from datapulse.db import (
    session_repository,
    user_repository,
    workspace_repository,
)
from datapulse.db.connection import get_db_connection
from datapulse.security.passwords import hash_password, verify_password
from datapulse.security.tokens import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    hash_refresh_token,
)

REFRESH_TOKEN_EXPIRE_DAYS = 7


class AuthenticationError(Exception):
    """Base exception for authentication-related failures."""


class EmailAlreadyRegisteredError(AuthenticationError):
    """Raised when a registration email is already in use."""


class InvalidCredentialsError(AuthenticationError):
    """Raised when login credentials are invalid."""


class InactiveAccountError(AuthenticationError):
    """Raised when an account is inactive."""


class InvalidRefreshTokenError(AuthenticationError):
    """Raised when a refresh token is invalid, expired, or revoked."""


class InvalidAccessTokenError(AuthenticationError):
    """Raised when an access token is invalid or expired."""


def _create_session_tokens(
    user_id: str,
    connection: Connection,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> dict:
    """Create access and refresh tokens and persist the refresh-token hash."""

    refresh_token = create_refresh_token()
    refresh_token_hash = hash_refresh_token(refresh_token)

    expires_at = datetime.now(UTC) + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)

    session_repository.create_session(
        user_id=user_id,
        refresh_token_hash=refresh_token_hash,
        expires_at=expires_at,
        user_agent=user_agent,
        ip_address=ip_address,
        connection=connection,
    )

    access_token = create_access_token(str(user_id))

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


def register_user(
    full_name: str,
    email: str,
    password: str,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> dict:
    """Register a user, assign a workspace, and create an authenticated session.

    User creation, workspace assignment, and session creation share one
    PostgreSQL transaction.
    """

    if not isinstance(password, str) or len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    if len(password) > 128:
        raise ValueError("Password cannot exceed 128 characters.")

    password_hash = hash_password(password)

    connection = get_db_connection()

    try:
        try:
            user = user_repository.create_user(
                full_name=full_name,
                email=email,
                password_hash=password_hash,
                connection=connection,
            )
        except errors.UniqueViolation as exc:
            raise EmailAlreadyRegisteredError(
                "An account with this email address already exists."
            ) from exc

        workspace = workspace_repository.assign_workspace_for_new_user(
            user_id=user["user_id"],
            full_name=user["full_name"],
            connection=connection,
        )

        tokens = _create_session_tokens(
            user_id=str(user["user_id"]),
            connection=connection,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        connection.commit()

        return {
            "user": user,
            "workspace": workspace,
            "tokens": tokens,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def authenticate_user(
    email: str,
    password: str,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> dict:
    """Authenticate a user and create a new session."""

    if not isinstance(password, str) or not password:
        raise InvalidCredentialsError("Invalid email or password.")

    user = user_repository.get_user_by_email(email)

    if user is None:
        raise InvalidCredentialsError("Invalid email or password.")

    if not verify_password(password, user["password_hash"]):
        raise InvalidCredentialsError("Invalid email or password.")

    if not user["is_active"]:
        raise InactiveAccountError("This account is inactive.")

    connection = get_db_connection()

    try:
        tokens = _create_session_tokens(
            user_id=str(user["user_id"]),
            connection=connection,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        public_user = user_repository.get_user_by_id(
            user["user_id"],
            connection=connection,
        )

        workspaces = workspace_repository.get_user_workspaces(
            user["user_id"],
            connection=connection,
        )

        connection.commit()

        return {
            "user": public_user,
            "workspaces": workspaces,
            "tokens": tokens,
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def refresh_session(
    refresh_token: str,
    user_agent: str | None = None,
    ip_address: str | None = None,
) -> dict:
    """Rotate a refresh token and issue a new access token.

    The existing session row is locked during rotation so concurrent
    requests cannot successfully reuse the same refresh token.
    """

    if not isinstance(refresh_token, str) or not refresh_token:
        raise InvalidRefreshTokenError("Invalid refresh token.")

    old_token_hash = hash_refresh_token(refresh_token)

    connection = get_db_connection()

    try:
        old_session = session_repository.get_active_session_by_token_hash(
            old_token_hash,
            connection=connection,
            for_update=True,
        )

        if old_session is None:
            raise InvalidRefreshTokenError(
                "Refresh token is invalid, expired, or revoked."
            )

        user = user_repository.get_user_by_id(
            old_session["user_id"],
            connection=connection,
        )

        if user is None or not user["is_active"]:
            session_repository.revoke_session_by_id(
                old_session["session_id"],
                connection=connection,
            )

            connection.commit()

            raise InactiveAccountError("This account is inactive.")

        session_repository.revoke_session_by_id(
            old_session["session_id"],
            connection=connection,
        )

        tokens = _create_session_tokens(
            user_id=str(user["user_id"]),
            connection=connection,
            user_agent=user_agent,
            ip_address=ip_address,
        )

        connection.commit()

        return {
            "user": user,
            "tokens": tokens,
        }

    except AuthenticationError:
        connection.rollback()
        raise

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def logout_user(refresh_token: str) -> bool:
    """Revoke the session associated with a refresh token."""

    if not isinstance(refresh_token, str) or not refresh_token:
        return False

    token_hash = hash_refresh_token(refresh_token)

    return session_repository.revoke_session_by_token_hash(token_hash)


def get_current_user(access_token: str) -> dict:
    """Validate an access token and retrieve its active user account."""

    claims = decode_access_token(access_token)

    if claims is None:
        raise InvalidAccessTokenError("Invalid or expired access token.")

    user = user_repository.get_user_by_id(claims["sub"])

    if user is None or not user["is_active"]:
        raise InvalidAccessTokenError("User account is unavailable.")

    workspaces = workspace_repository.get_user_workspaces(user["user_id"])

    return {
        "user": user,
        "workspaces": workspaces,
    }
