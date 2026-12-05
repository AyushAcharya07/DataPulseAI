from uuid import UUID, uuid4

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from datapulse.db.connection import get_db_connection


def register_pipeline(
    pipeline_name,
    *,
    workspace_id,
    description=None,
    script_storage_key=None,
    dependency_storage_key=None,
    configuration=None,
    pipeline_id=None,
):
    """Register a pipeline inside a specific workspace."""

    registered_pipeline_id = pipeline_id or uuid4()
    registered_workspace_id = UUID(str(workspace_id))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO pipeline_registry (
                    pipeline_id,
                    workspace_id,
                    pipeline_name,
                    description,
                    script_storage_key,
                    dependency_storage_key,
                    configuration
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id, pipeline_id;
                """,
                (
                    registered_pipeline_id,
                    registered_workspace_id,
                    pipeline_name,
                    description,
                    script_storage_key,
                    dependency_storage_key,
                    Jsonb(configuration or {}),
                ),
            )

            result = cursor.fetchone()

        connection.commit()

        return {
            "id": result[0],
            "pipeline_id": result[1],
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_all_pipelines(workspace_id):
    """Retrieve pipelines belonging only to the specified workspace."""

    registered_workspace_id = UUID(str(workspace_id))
    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM pipeline_registry
                WHERE workspace_id = %s
                ORDER BY created_at DESC;
                """,
                (registered_workspace_id,),
            )

            pipelines = cursor.fetchall()

        return pipelines

    finally:
        connection.close()


def get_pipeline_by_id(pipeline_id, workspace_id):
    """Retrieve a pipeline by UUID within the specified workspace."""

    registered_pipeline_id = UUID(str(pipeline_id))
    registered_workspace_id = UUID(str(workspace_id))

    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM pipeline_registry
                WHERE pipeline_id = %s
                  AND workspace_id = %s;
                """,
                (
                    registered_pipeline_id,
                    registered_workspace_id,
                ),
            )

            pipeline = cursor.fetchone()

        return pipeline

    finally:
        connection.close()


def update_pipeline_status(pipeline_id, workspace_id, status):
    """Update a pipeline's status within the specified workspace."""

    if status not in ("ACTIVE", "INACTIVE"):
        raise ValueError("Status must be ACTIVE or INACTIVE")

    registered_pipeline_id = UUID(str(pipeline_id))
    registered_workspace_id = UUID(str(workspace_id))

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE pipeline_registry
                SET status = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE pipeline_id = %s
                  AND workspace_id = %s
                RETURNING pipeline_id, status;
                """,
                (
                    status,
                    registered_pipeline_id,
                    registered_workspace_id,
                ),
            )

            result = cursor.fetchone()

        connection.commit()

        return result

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
