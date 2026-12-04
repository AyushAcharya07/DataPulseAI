from datetime import datetime

import pipeline_jobs.sales_pipeline as sales_pipeline


def test_execution_report_timestamps_and_duration(
    create_sales_csv,
    output_file,
):
    input_file = create_sales_csv(
        "sales.csv",
        (
            "order_id,customer_id,product,quantity,price,order_date\n"
            "1001,C101,Laptop,1,55000,2026-11-01\n"
        ),
    )

    report = sales_pipeline.run_sales_pipeline(input_file)

    started_at = datetime.fromisoformat(report["started_at"])
    completed_at = datetime.fromisoformat(report["completed_at"])

    assert started_at.tzinfo is not None
    assert completed_at.tzinfo is not None
    assert completed_at >= started_at
    assert report["duration_seconds"] >= 0
