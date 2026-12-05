from uuid import UUID

from psycopg import Connection
from psycopg.rows import dict_row

from datapulse.db.connection import get_db_connection


def assign_workspace_for_new_user(
    user_id: UUID | str,
    full_name: str,
    *,
    connection: Connection | None = None,
) -> dict:
    """Assign a newly registered user to an appropriate workspace.

    The first registered user becomes OWNER of the existing initial workspace.
    Subsequent users receive a new, isolated workspace of their own.

    Locking the initial workspace row serializes concurrent registrations,
    preventing multiple users from claiming initial ownership.

    An optional connection allows this operation to participate in a
    transaction managed by the calling service.
    """

    normalized_user_id = UUID(str(user_id))

    if not isinstance(full_name, str) or not full_name.strip():
        raise ValueError("Full name is required.")

    workspace_name = f"{full_name.strip()}'s Workspace"[:120]

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT workspace_id
                FROM workspaces
                WHERE is_initial_workspace = TRUE
                FOR UPDATE;
                """
            )

            initial_workspace = cursor.fetchone()

            if initial_workspace is None:
                raise RuntimeError("Initial DataPulse workspace was not found.")

            initial_workspace_id = initial_workspace["workspace_id"]

            cursor.execute(
                """
                SELECT membership_id
                FROM workspace_memberships
                WHERE workspace_id = %s
                  AND role = 'OWNER'
                LIMIT 1;
                """,
                (initial_workspace_id,),
            )

            initial_owner = cursor.fetchone()

            if initial_owner is None:
                workspace_id = initial_workspace_id
                assigned_workspace_name = "DataPulse Workspace"
                is_initial_workspace = True

            else:
                cursor.execute(
                    """
                    INSERT INTO workspaces (
                        name,
                        is_initial_workspace
                    )
                    VALUES (%s, FALSE)
                    RETURNING workspace_id, name, is_initial_workspace;
                    """,
                    (workspace_name,),
                )

                workspace = cursor.fetchone()

                workspace_id = workspace["workspace_id"]
                assigned_workspace_name = workspace["name"]
                is_initial_workspace = workspace["is_initial_workspace"]

            cursor.execute(
                """
                INSERT INTO workspace_memberships (
                    workspace_id,
                    user_id,
                    role
                )
                VALUES (%s, %s, 'OWNER')
                RETURNING
                    membership_id,
                    workspace_id,
                    user_id,
                    role,
                    joined_at;
                """,
                (workspace_id, normalized_user_id),
            )

            membership = cursor.fetchone()

        if owns_connection:
            db_connection.commit()

        return {
            **membership,
            "workspace_name": assigned_workspace_name,
            "is_initial_workspace": is_initial_workspace,
        }

    except Exception:
        if owns_connection:
            db_connection.rollback()
        raise

    finally:
        if owns_connection:
            db_connection.close()


def get_user_workspaces(
    user_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> list[dict]:
    """Retrieve all workspaces accessible to a user."""

    normalized_user_id = UUID(str(user_id))

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    w.workspace_id,
                    w.name,
                    w.is_initial_workspace,
                    w.created_at,
                    wm.membership_id,
                    wm.role,
                    wm.joined_at
                FROM workspace_memberships AS wm
                INNER JOIN workspaces AS w
                    ON w.workspace_id = wm.workspace_id
                WHERE wm.user_id = %s
                ORDER BY wm.joined_at ASC;
                """,
                (normalized_user_id,),
            )

            workspaces = cursor.fetchall()

        return workspaces

    finally:
        if owns_connection:
            db_connection.close()


def get_workspace_membership(
    user_id: UUID | str,
    workspace_id: UUID | str,
    *,
    connection: Connection | None = None,
) -> dict | None:
    """Retrieve a user's membership in a specific workspace."""

    normalized_user_id = UUID(str(user_id))
    normalized_workspace_id = UUID(str(workspace_id))

    owns_connection = connection is None
    db_connection = connection or get_db_connection()

    try:
        with db_connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    membership_id,
                    workspace_id,
                    user_id,
                    role,
                    joined_at
                FROM workspace_memberships
                WHERE user_id = %s
                  AND workspace_id = %s;
                """,
                (normalized_user_id, normalized_workspace_id),
            )

            membership = cursor.fetchone()

        return membership

    finally:
        if owns_connection:
            db_connection.close()
