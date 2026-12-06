from datetime import datetime
from uuid import UUID

from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from datapulse.db.connection import get_db_connection


def save_execution_report(
    report,
    pipeline_name,
    *,
    workspace_id,
    pipeline_id=None,
):
    """Save an execution report inside a specific workspace."""

    registered_workspace_id = UUID(str(workspace_id))

    registered_pipeline_id = UUID(str(pipeline_id)) if pipeline_id is not None else None

    metrics = report["metrics"]

    started_at = datetime.fromisoformat(report["started_at"].replace("Z", "+00:00"))

    completed_at_value = report.get("completed_at")

    completed_at = (
        datetime.fromisoformat(completed_at_value.replace("Z", "+00:00"))
        if completed_at_value
        else None
    )

    error = report.get("error")
    metadata_warning = report.get("metadata_warning")

    connection = get_db_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO pipeline_executions (
                    execution_id,
                    pipeline_id,
                    workspace_id,
                    pipeline_name,
                    status,
                    started_at,
                    completed_at,
                    duration_seconds,
                    source_records,
                    processed_records,
                    records_removed,
                    output_file,
                    error,
                    metadata_warning
                )
                VALUES (
                    %s, %s, %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s, %s
                )
                RETURNING id;
                """,
                (
                    UUID(report["execution_id"]),
                    registered_pipeline_id,
                    registered_workspace_id,
                    pipeline_name,
                    report["status"],
                    started_at,
                    completed_at,
                    report["duration_seconds"],
                    metrics["source_records"],
                    metrics["processed_records"],
                    metrics["records_removed"],
                    report.get("output_file"),
                    Jsonb(error) if error is not None else None,
                    (Jsonb(metadata_warning) if metadata_warning is not None else None),
                ),
            )

            execution_record_id = cursor.fetchone()[0]

        connection.commit()

        return execution_record_id

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_execution_history(workspace_id, limit=50):
    """Retrieve recent execution records belonging to a workspace."""

    registered_workspace_id = UUID(str(workspace_id))
    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    execution_id,
                    pipeline_id,
                    workspace_id,
                    pipeline_name,
                    status,
                    started_at,
                    completed_at,
                    duration_seconds,
                    source_records,
                    processed_records,
                    records_removed,
                    output_file,
                    error,
                    metadata_warning,
                    created_at
                FROM pipeline_executions
                WHERE workspace_id = %s
                ORDER BY started_at DESC
                LIMIT %s;
                """,
                (registered_workspace_id, limit),
            )

            executions = cursor.fetchall()

        return executions

    finally:
        connection.close()


def get_executions_by_pipeline(pipeline_name, workspace_id, limit=50):
    """Retrieve a pipeline's execution records within a workspace."""

    registered_workspace_id = UUID(str(workspace_id))
    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM pipeline_executions
                WHERE pipeline_name = %s
                  AND workspace_id = %s
                ORDER BY started_at DESC
                LIMIT %s;
                """,
                (
                    pipeline_name,
                    registered_workspace_id,
                    limit,
                ),
            )

            executions = cursor.fetchall()

        return executions

    finally:
        connection.close()


def get_execution_by_id(execution_id, workspace_id):
    """Retrieve an execution UUID only within the specified workspace."""

    registered_execution_id = UUID(str(execution_id))
    registered_workspace_id = UUID(str(workspace_id))

    connection = get_db_connection()

    try:
        with connection.cursor(row_factory=dict_row) as cursor:
            cursor.execute(
                """
                SELECT *
                FROM pipeline_executions
                WHERE execution_id = %s
                  AND workspace_id = %s;
                """,
                (
                    registered_execution_id,
                    registered_workspace_id,
                ),
            )

            execution = cursor.fetchone()

        return execution

    finally:
        connection.close()
