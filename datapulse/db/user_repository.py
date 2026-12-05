from uuid import UUID

from psycopg import Connection
from psycopg.rows import dict_row

from datapulse.db.connection import get_db_connection

_PUBLIC_USER_COLUMNS = """
    user_id,
    full_name,
    email,
    is_active,
    email_verified_at,
    created_at,
    updated_at
"""


def _normalize_email(email: str) -> str:
    """Normalize an email address before database operations."""

    if not isinstance(email, str) or not email.strip():
        raise ValueError("A valid email address is required.")

    return email.strip().lower()


def create_user(
    full_name: str,
    email: str,
    password_hash: str,
    *,
    connection: Connection | None = None,
) -> dict:
    """Create a new user account and return its public details.

    The password hash is persisted but never included in the returned record.

    An optional connection allows this operation to participate in a
    transaction managed by the calling service.
    """

    if not isinstance(full_name, str) or not full_name.strip():
        raise ValueError("Full name is required.")

    full_name = full_name.strip()

    if len(full_name) > 120:
        raise ValueError("Full name cannot exceed 120 characters.")

    if not isinstance(password_hash, str) or not password_hash.strip():
        raise ValueError("Password hash is required.")

    normalized_email = _normalize_email(email)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                INSERT INTO users (
                    full_name,
                    email,
                    password_hash
                )
                VALUES (%s, %s, %s)
                RETURNING
                    user_id,
                    full_name,
                    email,
                    is_active,
                    email_verified_at,
                    created_at,
                    updated_at;
                """,
                (full_name, normalized_email, password_hash),
            )

            user = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return user

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def get_user_by_email(
    email: str,
    *,
    connection: Connection | None = None,
) -> dict | None:
    """Retrieve a user by normalized email.

    Includes password_hash for internal authentication workflows.
    Never expose this result directly through an API response.
    """

    normalized_email = _normalize_email(email)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    user_id,
                    full_name,
                    email,
                    password_hash,
                    is_active,
                    email_verified_at,
                    created_at,
                    updated_at
                FROM users
                WHERE email = %s;
                """,
                (normalized_email,),
            )

            user = cursor.fetchone()

        return user

    finally:
        if owns_connection:
            db_connection.close()


def get_user_by_id(
    user_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> dict | None:
    """Retrieve a user by UUID without exposing the password hash."""

    normalized_user_id = UUID(str(user_id))

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                f"""
                SELECT {_PUBLIC_USER_COLUMNS}
                FROM users
                WHERE user_id = %s;
                """,
                (normalized_user_id,),
            )

            user = cursor.fetchone()

        return user

    finally:
        if owns_connection:
            db_connection.close()


def email_exists(
    email: str,
    *,
    connection: Connection | None = None,
) -> bool:
    """Check whether an email address is already registered."""

    normalized_email = _normalize_email(email)

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT EXISTS (
                    SELECT 1
                    FROM users
                    WHERE email = %s
                );
                """,
                (normalized_email,),
            )

            result = cursor.fetchone()

        return result[0]

    finally:
        if owns_connection:
            db_connection.close()
