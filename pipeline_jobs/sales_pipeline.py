import logging
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

# ----------------------------------
# 1. Project paths
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

INPUT_FILE = BASE_DIR / "data" / "sales.csv"
OUTPUT_FILE = BASE_DIR / "output" / "processed_sales.csv"
LOG_FILE = BASE_DIR / "logs" / "sales_pipeline.log"


# ----------------------------------
# 2. Logging configuration
# ----------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler()],
)

logger = logging.getLogger(__name__)


def build_execution_report(
    execution_id,
    status,
    started_at,
    completed_at,
    duration_seconds,
    source_records,
    processed_records,
    records_removed,
    output_file=None,
    error=None,
):
    return {
        "execution_id": execution_id,
        "status": status,
        "started_at": started_at.isoformat(),
        "completed_at": completed_at.isoformat(),
        "duration_seconds": duration_seconds,
        "metrics": {
            "source_records": source_records,
            "processed_records": processed_records,
            "records_removed": records_removed,
        },
        "output_file": str(output_file) if output_file else None,
        "error": error,
    }


# ----------------------------------
# 3. Pipeline execution
# ----------------------------------


def run_sales_pipeline(input_file=INPUT_FILE):

    # Execution metadata
    execution_id = str(uuid.uuid4())

    started_at = datetime.now(UTC)
    start_time = time.perf_counter()

    current_stage = "INITIALIZATION"

    source_records = 0
    processed_records = 0
    records_removed = 0

    logger.info("Sales pipeline execution started")
    logger.info(f"Execution ID: {execution_id}")
    logger.info(f"Started at: {started_at.isoformat()}")

    try:
        # STEP 1: Extract

        current_stage = "EXTRACTION"
        logger.info("Extracting source data")

        df = pd.read_csv(input_file)

        source_records = len(df)

        logger.info(f"Records extracted: {source_records}")

        # STEP 2: Data cleaning

        current_stage = "CLEANING"
        logger.info("Cleaning data")

        df.columns = df.columns.str.strip().str.lower()

        records_before_cleaning = len(df)

        df = df.drop_duplicates(subset=["order_id"])

        records_removed = records_before_cleaning - len(df)

        df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")

        df["price"] = pd.to_numeric(df["price"], errors="coerce")

        df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

        # STEP 3: Data validation

        current_stage = "VALIDATION"
        logger.info("Validating data")

        if df["order_id"].isnull().any():
            raise ValueError("Order ID contains null values")

        if df["customer_id"].isnull().any():
            raise ValueError("Customer ID contains null values")

        if df["order_date"].isnull().any():
            raise ValueError("Invalid order date values detected")

        if df["quantity"].isnull().any():
            raise ValueError("Invalid quantity values detected")

        if df["price"].isnull().any():
            raise ValueError("Invalid price values detected")

        if (df["quantity"] <= 0).any():
            raise ValueError("Quantity must be greater than zero")

        if (df["price"] < 0).any():
            raise ValueError("Price cannot be negative")

        # STEP 4: Transformation

        current_stage = "TRANSFORMATION"
        logger.info("Transforming data")

        df["total_amount"] = df["quantity"] * df["price"]

        df["order_year"] = df["order_date"].dt.year

        df["order_month"] = df["order_date"].dt.month

        # STEP 5: Aggregation
        current_stage = "AGGREGATION"
        logger.info("Calculating sales summary")

        sales_summary = df.groupby("product")["total_amount"].sum().reset_index()

        # STEP 6: Load
        current_stage = "LOADING"
        logger.info("Loading processed data")

        OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

        df.to_csv(OUTPUT_FILE, index=False)

        # STEP 7: Pipeline metrics

        current_stage = "METRICS"
        processed_records = len(df)

        duration = round(time.perf_counter() - start_time, 2)

        logger.info("Sales pipeline completed successfully")

        logger.info(f"Source records: {source_records}")

        logger.info(f"Processed records: {processed_records}")

        logger.info(f"Execution duration: {duration} seconds")

        logger.info(f"Output location: {OUTPUT_FILE}")

        logger.info("Sales summary:")

        logger.info("\n" + sales_summary.to_string(index=False))

        completed_at = datetime.now(UTC)
        duration = round(time.perf_counter() - start_time, 2)

        report = build_execution_report(
            execution_id=execution_id,
            status="SUCCESS",
            started_at=started_at,
            completed_at=completed_at,
            duration_seconds=duration,
            source_records=source_records,
            processed_records=processed_records,
            records_removed=records_removed,
            output_file=OUTPUT_FILE,
        )

        return report

    except Exception as e:
        completed_at = datetime.now(UTC)
        duration = round(time.perf_counter() - start_time, 2)

        logger.exception("Sales pipeline failed")

        error_details = {
            "type": type(e).__name__,
            "message": str(e),
            "stage": current_stage,
        }

        report = build_execution_report(
            execution_id=execution_id,
            status="FAILED",
            started_at=started_at,
            completed_at=completed_at,
            duration_seconds=duration,
            source_records=source_records,
            processed_records=0,
            records_removed=records_removed,
            error=error_details,
        )

        return report


# ----------------------------------
# 4. Standalone execution
# ----------------------------------

if __name__ == "__main__":
    result = run_sales_pipeline()

    print("\n========== PIPELINE RESULT ==========")

    print(result)
