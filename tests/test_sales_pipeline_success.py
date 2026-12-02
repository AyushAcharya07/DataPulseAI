import pipeline_jobs.sales_pipeline as sales_pipeline


def test_successful_pipeline_execution(create_sales_csv, output_file):
    input_file = create_sales_csv(
        "sales.csv",
        (
            "order_id,customer_id,product,quantity,price,order_date\n"
            "1001,C101,Laptop,1,55000,2026-11-01\n"
            "1002,C102,Mouse,2,500,2026-11-02\n"
        ),
    )

    report = sales_pipeline.run_sales_pipeline(input_file)

    assert report["status"] == "SUCCESS"
    assert report["execution_id"]
    assert report["output_file"] == str(output_file)
    assert report["error"] is None
    assert output_file.exists()


def test_execution_id_is_unique(create_sales_csv, output_file):
    input_file = create_sales_csv(
        "sales.csv",
        (
            "order_id,customer_id,product,quantity,price,order_date\n"
            "1001,C101,Laptop,1,55000,2026-11-01\n"
        ),
    )

    first_report = sales_pipeline.run_sales_pipeline(input_file)
    second_report = sales_pipeline.run_sales_pipeline(input_file)

    assert first_report["execution_id"] != second_report["execution_id"]


def test_duplicate_records_are_removed(create_sales_csv, output_file):
    input_file = create_sales_csv(
        "sales_duplicates.csv",
        (
            "order_id,customer_id,product,quantity,price,order_date\n"
            "1001,C101,Laptop,1,55000,2026-11-01\n"
            "1001,C101,Laptop,1,55000,2026-11-01\n"
            "1002,C102,Mouse,2,500,2026-11-02\n"
        ),
    )

    report = sales_pipeline.run_sales_pipeline(input_file)

    assert report["status"] == "SUCCESS"
    assert report["metrics"]["source_records"] == 3
    assert report["metrics"]["processed_records"] == 2
    assert report["metrics"]["records_removed"] == 1
