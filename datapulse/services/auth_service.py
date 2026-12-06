import hashlib
import secrets
from datetime import UTC, datetime, timedelta

from psycopg import Connection, errors

from datapulse.db import (
    password_reset_repository,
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
PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = 30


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


class InvalidPasswordResetTokenError(AuthenticationError):
    """Raised when a password-reset token is invalid, expired, or used."""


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


def _hash_password_reset_token(token: str) -> str:
    """Return the SHA-256 digest of a password-reset token."""

    if not isinstance(token, str) or not token:
        raise ValueError("Password-reset token must be a non-empty string.")

    return hashlib.sha256(token.encode("utf-8")).hexdigest()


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


def request_password_reset(email: str) -> str | None:
    """Create a password-reset token for an active account.

    Returns the raw token for the delivery layer. Only its SHA-256
    digest is persisted in PostgreSQL.

    Returns None for unknown or inactive accounts so callers can
    provide an account-enumeration-resistant response.
    """

    if not isinstance(email, str) or not email.strip():
        raise ValueError("A valid email address is required.")

    normalized_email = email.strip().lower()

    connection = get_db_connection()

    try:
        # Lock the account row so concurrent reset requests for the same
        # account cannot race while replacing its active reset token.
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT user_id, is_active
                FROM users
                WHERE email = %s
                FOR UPDATE;
                """,
                (normalized_email,),
            )

            user = cursor.fetchone()

        if user is None or not user[1]:
            connection.commit()
            return None

        user_id = user[0]

        raw_token = secrets.token_urlsafe(32)
        token_hash = _hash_password_reset_token(raw_token)

        expires_at = datetime.now(UTC) + timedelta(
            minutes=PASSWORD_RESET_TOKEN_EXPIRE_MINUTES
        )

        password_reset_repository.create_reset_token(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            connection=connection,
        )

        connection.commit()

        return raw_token

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def reset_user_password(
    token: str,
    new_password: str,
) -> bool:
    """Reset a user's password using a valid, single-use reset token.

    Password update, token consumption, invalidation of other reset
    tokens, and revocation of all user sessions share one transaction.
    """

    if not isinstance(new_password, str) or len(new_password) < 12:
        raise ValueError("Password must contain at least 12 characters.")

    if len(new_password) > 128:
        raise ValueError("Password cannot exceed 128 characters.")

    token_hash = _hash_password_reset_token(token)

    # Verify the token exists before performing the expensive Argon2id
    # password hash operation.
    initial_token = password_reset_repository.get_active_reset_token(token_hash)

    if initial_token is None:
        raise InvalidPasswordResetTokenError(
            "Password-reset token is invalid or expired."
        )

    new_password_hash = hash_password(new_password)

    connection = get_db_connection()

    try:
        # Keep account and token locks in a consistent order with
        # request_password_reset to avoid lock-order deadlocks.
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT user_id, is_active
                FROM users
                WHERE user_id = %s
                FOR UPDATE;
                """,
                (initial_token["user_id"],),
            )

            user = cursor.fetchone()

        if user is None or not user[1]:
            raise InvalidPasswordResetTokenError(
                "Password-reset token is invalid or expired."
            )

        # Recheck and lock the token after acquiring the account lock.
        # This prevents concurrent reuse of the same reset token.
        reset_token = password_reset_repository.get_active_reset_token(
            token_hash,
            connection=connection,
            for_update=True,
        )

        if reset_token is None:
            raise InvalidPasswordResetTokenError(
                "Password-reset token is invalid or expired."
            )

        if reset_token["user_id"] != initial_token["user_id"]:
            raise InvalidPasswordResetTokenError(
                "Password-reset token is invalid or expired."
            )

        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE users
                SET password_hash = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
                  AND is_active = TRUE;
                """,
                (
                    new_password_hash,
                    reset_token["user_id"],
                ),
            )

            if cursor.rowcount != 1:
                raise InvalidPasswordResetTokenError(
                    "Password-reset token is invalid or expired."
                )

        consumed = password_reset_repository.consume_reset_token(
            reset_token["reset_token_id"],
            connection=connection,
        )

        if not consumed:
            raise InvalidPasswordResetTokenError(
                "Password-reset token is invalid or expired."
            )

        password_reset_repository.revoke_active_tokens(
            reset_token["user_id"],
            connection=connection,
        )

        session_repository.revoke_all_user_sessions(
            reset_token["user_id"],
            connection=connection,
        )

        connection.commit()

        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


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
