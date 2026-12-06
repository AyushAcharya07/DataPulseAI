import re
from datetime import UTC, datetime
from uuid import UUID

from psycopg import Connection
from psycopg.rows import dict_row

from datapulse.db.connection import get_db_connection

_TOKEN_HASH_PATTERN = re.compile(r"^[0-9a-f]{64}$")


def _normalize_token_hash(token_hash: str) -> str:
    """Validate a SHA-256 password-reset token digest."""

    if not isinstance(token_hash, str) or not _TOKEN_HASH_PATTERN.fullmatch(token_hash):
        raise ValueError("A valid 64-character SHA-256 token hash is required.")

    return token_hash


def _normalize_user_id(user_id: UUID | str) -> UUID:
    """Normalize a user identifier to UUID."""

    return UUID(str(user_id))


def _validate_expiration(expires_at: datetime) -> None:
    """Validate that expiration is timezone-aware and in the future."""

    if not isinstance(expires_at, datetime):
        raise ValueError("Token expiration must be a datetime.")

    if expires_at.tzinfo is None or expires_at.utcoffset() is None:
        raise ValueError("Token expiration must be timezone-aware.")

    if expires_at <= datetime.now(UTC):
        raise ValueError("Token expiration must be in the future.")


def revoke_active_tokens(
    user_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> int:
    """Revoke all active password-reset tokens belonging to a user."""

    normalized_user_id = _normalize_user_id(user_id)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE password_reset_tokens
                SET revoked_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
                  AND consumed_at IS NULL
                  AND revoked_at IS NULL
                RETURNING reset_token_id;
                """,
                (normalized_user_id,),
            )

            revoked_tokens = cursor.fetchall()

        if owns_connection:
            db_connection.commit()

        return len(revoked_tokens)

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def create_reset_token(
    user_id: UUID | str,
    token_hash: str,
    expires_at: datetime,
    *,
    connection: Connection | None = None,
) -> dict:
    """Create a password-reset token after revoking previous active tokens."""

    normalized_user_id = _normalize_user_id(user_id)
    normalized_token_hash = _normalize_token_hash(token_hash)

    _validate_expiration(expires_at)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        revoke_active_tokens(
            normalized_user_id,
            connection=db_connection,
        )

        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                INSERT INTO password_reset_tokens (
                    user_id,
                    token_hash,
                    expires_at
                )
                VALUES (%s, %s, %s)
                RETURNING
                    reset_token_id,
                    user_id,
                    token_hash,
                    created_at,
                    expires_at,
                    consumed_at,
                    revoked_at;
                """,
                (
                    normalized_user_id,
                    normalized_token_hash,
                    expires_at,
                ),
            )

            reset_token = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return reset_token

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def get_active_reset_token(
    token_hash: str,
    *,
    connection: Connection | None = None,
    for_update: bool = False,
) -> dict | None:
    """Retrieve an active, unexpired reset token by its hash.

    Use for_update=True inside a transaction when the token is about
    to be consumed.
    """

    normalized_token_hash = _normalize_token_hash(token_hash)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            query = """
                SELECT
                    reset_token_id,
                    user_id,
                    token_hash,
                    created_at,
                    expires_at,
                    consumed_at,
                    revoked_at
                FROM password_reset_tokens
                WHERE token_hash = %s
                  AND consumed_at IS NULL
                  AND revoked_at IS NULL
                  AND expires_at > CURRENT_TIMESTAMP
            """

            if for_update:
                query += " FOR UPDATE"

            cursor.execute(query, (normalized_token_hash,))

            reset_token = cursor.fetchone()

        return reset_token

    finally:
        if owns_connection:
            db_connection.close()


def consume_reset_token(
    reset_token_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> bool:
    """Mark an active, unexpired password-reset token as consumed."""

    normalized_reset_token_id = UUID(str(reset_token_id))

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE password_reset_tokens
                SET consumed_at = CURRENT_TIMESTAMP
                WHERE reset_token_id = %s
                  AND consumed_at IS NULL
                  AND revoked_at IS NULL
                  AND expires_at > CURRENT_TIMESTAMP
                RETURNING reset_token_id;
                """,
                (normalized_reset_token_id,),
            )

            consumed_token = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return consumed_token is not None

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()
