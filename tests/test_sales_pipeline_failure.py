import pipeline_jobs.sales_pipeline as sales_pipeline


def test_validation_failure_report(create_sales_csv, output_file):
    input_file = create_sales_csv(
        "sales_negative_price.csv",
        (
            "order_id,customer_id,product,quantity,price,order_date\n"
            "1001,C101,Laptop,1,-55000,2026-11-01\n"
        ),
    )

    report = sales_pipeline.run_sales_pipeline(input_file)

    assert report["status"] == "FAILED"
    assert report["metrics"]["source_records"] == 1
    assert report["metrics"]["processed_records"] == 0
    assert report["output_file"] is None

    assert report["error"]["type"] == "ValueError"
    assert report["error"]["message"] == "Price cannot be negative"
    assert report["error"]["stage"] == "VALIDATION"


def test_missing_input_file_failure(tmp_path, output_file):
    missing_file = tmp_path / "nonexistent.csv"

    report = sales_pipeline.run_sales_pipeline(missing_file)

    assert report["status"] == "FAILED"
    assert report["execution_id"]
    assert report["metrics"]["source_records"] == 0
    assert report["metrics"]["processed_records"] == 0
    assert report["output_file"] is None

    assert report["error"]["type"] == "FileNotFoundError"
    assert report["error"]["stage"] == "EXTRACTION"
