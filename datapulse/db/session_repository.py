import re
from datetime import UTC, datetime
from uuid import UUID

from psycopg import Connection
from psycopg.rows import dict_row

from datapulse.db.connection import get_db_connection

_TOKEN_HASH_PATTERN = re.compile(r"^[0-9a-f]{64}$")


def _normalize_token_hash(token_hash: str) -> str:
    """Validate a SHA-256 refresh-token digest."""

    if not isinstance(token_hash, str) or not _TOKEN_HASH_PATTERN.fullmatch(token_hash):
        raise ValueError("A valid 64-character SHA-256 token hash is required.")

    return token_hash


def _normalize_user_id(user_id: UUID | str) -> UUID:
    """Normalize a user identifier to UUID."""

    return UUID(str(user_id))


def _validate_expiration(expires_at: datetime) -> None:
    """Validate that the session expiration is timezone-aware and in the future."""

    if not isinstance(expires_at, datetime):
        raise ValueError("Session expiration must be a datetime.")

    if expires_at.tzinfo is None or expires_at.utcoffset() is None:
        raise ValueError("Session expiration must be timezone-aware.")

    if expires_at <= datetime.now(UTC):
        raise ValueError("Session expiration must be in the future.")


def create_session(
    user_id: UUID | str,
    refresh_token_hash: str,
    expires_at: datetime,
    user_agent: str | None = None,
    ip_address: str | None = None,
    *,
    connection: Connection | None = None,
) -> dict:
    """Create a database-backed refresh-token session.

    Only the SHA-256 digest of the refresh token is persisted.

    An optional connection allows this operation to participate in a
    transaction managed by the calling service.
    """

    normalized_user_id = _normalize_user_id(user_id)
    normalized_token_hash = _normalize_token_hash(refresh_token_hash)

    _validate_expiration(expires_at)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                INSERT INTO user_sessions (
                    user_id,
                    refresh_token_hash,
                    expires_at,
                    user_agent,
                    ip_address
                )
                VALUES (%s, %s, %s, %s, %s)
                RETURNING
                    session_id,
                    user_id,
                    refresh_token_hash,
                    created_at,
                    expires_at,
                    last_used_at,
                    revoked_at,
                    user_agent,
                    ip_address;
                """,
                (
                    normalized_user_id,
                    normalized_token_hash,
                    expires_at,
                    user_agent,
                    ip_address,
                ),
            )

            session = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return session

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def get_active_session_by_token_hash(
    refresh_token_hash: str,
    *,
    connection: Connection | None = None,
    for_update: bool = False,
) -> dict | None:
    """Retrieve an unexpired, non-revoked session using its token hash.

    Set for_update=True when the caller needs to lock the session row
    within a transaction, such as during refresh-token rotation.
    """

    normalized_token_hash = _normalize_token_hash(refresh_token_hash)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            query = """
                SELECT
                    session_id,
                    user_id,
                    refresh_token_hash,
                    created_at,
                    expires_at,
                    last_used_at,
                    revoked_at,
                    user_agent,
                    ip_address
                FROM user_sessions
                WHERE refresh_token_hash = %s
                  AND revoked_at IS NULL
                  AND expires_at > CURRENT_TIMESTAMP
            """

            if for_update:
                query += " FOR UPDATE"

            cursor.execute(query, (normalized_token_hash,))

            session = cursor.fetchone()

        return session

    finally:
        if owns_connection:
            db_connection.close()


def update_session_last_used(
    session_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> bool:
    """Update the last-used timestamp of an active session."""

    normalized_session_id = UUID(str(session_id))

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE user_sessions
                SET last_used_at = CURRENT_TIMESTAMP
                WHERE session_id = %s
                  AND revoked_at IS NULL
                  AND expires_at > CURRENT_TIMESTAMP
                RETURNING session_id;
                """,
                (normalized_session_id,),
            )

            updated_session = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return updated_session is not None

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def revoke_session_by_id(
    session_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> bool:
    """Revoke a session by its session UUID."""

    normalized_session_id = UUID(str(session_id))

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE user_sessions
                SET revoked_at = CURRENT_TIMESTAMP
                WHERE session_id = %s
                  AND revoked_at IS NULL
                RETURNING session_id;
                """,
                (normalized_session_id,),
            )

            revoked_session = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return revoked_session is not None

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def revoke_session_by_token_hash(
    refresh_token_hash: str,
    *,
    connection: Connection | None = None,
) -> bool:
    """Revoke a session using its refresh-token hash."""

    normalized_token_hash = _normalize_token_hash(refresh_token_hash)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE user_sessions
                SET revoked_at = CURRENT_TIMESTAMP
                WHERE refresh_token_hash = %s
                  AND revoked_at IS NULL
                RETURNING session_id;
                """,
                (normalized_token_hash,),
            )

            revoked_session = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return revoked_session is not None

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def revoke_all_user_sessions(
    user_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> int:
    """Revoke all active sessions belonging to a user.

    Returns the number of sessions revoked.
    """

    normalized_user_id = _normalize_user_id(user_id)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE user_sessions
                SET revoked_at = CURRENT_TIMESTAMP
                WHERE user_id = %s
                  AND revoked_at IS NULL
                RETURNING session_id;
                """,
                (normalized_user_id,),
            )

            revoked_sessions = cursor.fetchall()

        if owns_connection:
            db_connection.commit()

        return len(revoked_sessions)

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()
