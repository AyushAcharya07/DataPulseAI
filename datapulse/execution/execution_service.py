from datapulse.db.execution_repository import save_execution_report


def execute_pipeline(pipeline_function, pipeline_name):
    """Execute a pipeline and persist its execution report."""

    # Execute the ETL pipeline
    execution_report = pipeline_function()

    # Save the execution report in PostgreSQL
    database_record_id = save_execution_report(
        execution_report,
        pipeline_name,
    )

    return {
        "execution_report": execution_report,
        "database_record_id": database_record_id,
    }
