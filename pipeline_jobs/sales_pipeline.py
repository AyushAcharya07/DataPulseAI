from pathlib import Path
import pandas as pd
import logging
import time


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
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# ----------------------------------
# 3. Pipeline execution
# ----------------------------------

def run_sales_pipeline(input_file=INPUT_FILE):

    start_time = time.time()

    logger.info("Sales pipeline execution started")

    try:

        # STEP 1: Extract
        logger.info("Extracting source data")

        df = pd.read_csv(input_file)

        source_records = len(df)

        logger.info(f"Records extracted: {source_records}")


        # STEP 2: Data cleaning
        logger.info("Cleaning data")

        df.columns = df.columns.str.strip().str.lower()

        df = df.drop_duplicates(subset=["order_id"])

        df["quantity"] = pd.to_numeric(
            df["quantity"],
            errors="coerce"
        )

        df["price"] = pd.to_numeric(
            df["price"],
            errors="coerce"
        )

        df["order_date"] = pd.to_datetime(
            df["order_date"],
            errors="coerce"
        )


        # STEP 3: Data validation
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
        logger.info("Transforming data")

        df["total_amount"] = df["quantity"] * df["price"]

        df["order_year"] = df["order_date"].dt.year

        df["order_month"] = df["order_date"].dt.month


        # STEP 5: Aggregation
        logger.info("Calculating sales summary")

        sales_summary = (
            df.groupby("product")
            ["total_amount"]
            .sum()
            .reset_index()
        )


        # STEP 6: Load
        logger.info("Loading processed data")

        OUTPUT_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        df.to_csv(
            OUTPUT_FILE,
            index=False
        )


        # STEP 7: Pipeline metrics
        processed_records = len(df)

        duration = round(
            time.time() - start_time,
            2
        )

        logger.info("Sales pipeline completed successfully")

        logger.info(f"Source records: {source_records}")

        logger.info(f"Processed records: {processed_records}")

        logger.info(f"Execution duration: {duration} seconds")

        logger.info(f"Output location: {OUTPUT_FILE}")

        logger.info("Sales summary:")

        logger.info("\n" + sales_summary.to_string(index=False))


        # Return execution information
        return {
            "status": "SUCCESS",
            "source_records": source_records,
            "processed_records": processed_records,
            "duration_seconds": duration,
            "output_file": str(OUTPUT_FILE)
        }


    except Exception as e:

        logger.exception("Sales pipeline failed")

        return {
            "status": "FAILED",
            "error": str(e)
        }


# ----------------------------------
# 4. Standalone execution
# ----------------------------------

if __name__ == "__main__":

    result = run_sales_pipeline()

    print("\n========== PIPELINE RESULT ==========")

    print(result)