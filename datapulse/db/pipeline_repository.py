from uuid import UUID, uuid4

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from datapulse.db.connection import get_db_connection


def register_pipeline(
    pipeline_name,
    description=None,
    script_storage_key=None,
    dependency_storage_key=None,
    configuration=None,
    pipeline_id=None,
):
    """Register a new pipeline in PostgreSQL."""

    pipeline_id = pipeline_id or uuid4()

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO pipeline_registry (
                    pipeline_id,
                    pipeline_name,
                    description,
                    script_storage_key,
                    dependency_storage_key,
                    configuration
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id, pipeline_id;
                """,
                (
                    pipeline_id,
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


def get_all_pipelines():
    """Retrieve all registered pipelines."""

    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM pipeline_registry
                ORDER BY created_at DESC;
                """
            )

            pipelines = cursor.fetchall()

        return pipelines

    finally:
        connection.close()


def get_pipeline_by_id(pipeline_id):
    """Retrieve a registered pipeline using its UUID."""

    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM pipeline_registry
                WHERE pipeline_id = %s;
                """,
                (UUID(str(pipeline_id)),),
            )

            pipeline = cursor.fetchone()

        return pipeline

    finally:
        connection.close()


def update_pipeline_status(pipeline_id, status):
    """Update the status of a registered pipeline."""

    if status not in ("ACTIVE", "INACTIVE"):
        raise ValueError("Status must be ACTIVE or INACTIVE")

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                UPDATE pipeline_registry
                SET status = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE pipeline_id = %s
                RETURNING pipeline_id, status;
                """,
                (status, UUID(str(pipeline_id))),
            )

            updated_pipeline = cursor.fetchone()

        connection.commit()

        return updated_pipeline

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
