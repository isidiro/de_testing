from __future__ import annotations

import sys
from pyspark.sql import DataFrame
from pyspark.sql import functions as F

from common.config import load_config
from common.data_quality import drop_null_keys, deduplicate
from common.glue_context import build_glue_context
from common.logger import get_logger
from common.s3_paths import S3Paths
from common.schema import CUSTOMER_SCHEMA, ORDER_SCHEMA


def clean_customers(df: DataFrame) -> DataFrame:
    return (
        df.select(
            F.col("customer_id").cast("string").alias("customer_id"),
            F.trim(F.col("customer_name")).alias("customer_name"),
            F.lower(F.trim(F.col("email"))).alias("email"),
            F.upper(F.trim(F.col("country"))).alias("country"),
            F.col("updated_at").cast("timestamp").alias("updated_at"),
        )
    )


def clean_orders(df: DataFrame) -> DataFrame:
    return (
        df.select(
            F.col("order_id").cast("string").alias("order_id"),
            F.col("customer_id").cast("string").alias("customer_id"),
            F.col("order_date").cast("date").alias("order_date"),
            F.col("order_amount").cast("double").alias("order_amount"),
            F.upper(F.trim(F.col("status"))).alias("status"),
            F.col("updated_at").cast("timestamp").alias("updated_at"),
        )
    )


def build_silver_dataset(customers: DataFrame, orders: DataFrame) -> DataFrame:
    return (
        orders.join(customers, on="customer_id", how="left")
        .withColumn("order_month", F.date_format(F.col("order_date"), "yyyy-MM"))
    )


def main(argv: list[str]) -> None:
    args = {argv[i].replace("--", ""): argv[i + 1] for i in range(1, len(argv) - 1, 2) if argv[i].startswith("--")}
    env = args.get("ENV", "dev")
    app_name = args.get("JOB_NAME", "customer_orders_silver")
    source_bucket = args.get("source_bucket", "sample-raw-dev")
    target_bucket = args.get("target_bucket", "sample-curated-dev")
    raw_prefix = args.get("raw_prefix", "landing")
    curated_prefix = args.get("curated_prefix", "curated")

    config = load_config(env)
    logger = get_logger(app_name, config.log_level)
    spark, _ = build_glue_context(app_name)

    raw_paths = S3Paths(source_bucket, raw_prefix)
    curated_paths = S3Paths(target_bucket, curated_prefix)

    logger.info("Reading source datasets")
    customers = spark.read.schema(CUSTOMER_SCHEMA).parquet(raw_paths.uri("customers"))
    orders = spark.read.schema(ORDER_SCHEMA).parquet(raw_paths.uri("orders"))

    customers_clean = deduplicate(
        drop_null_keys(clean_customers(customers), ["customer_id"]),
        ["customer_id"],
        "updated_at",
    )

    # BUG: deduplicating orders by customer_id instead of order_id
    # This silently drops multiple orders for the same customer.
    orders_clean = deduplicate(
        drop_null_keys(clean_orders(orders), ["order_id", "customer_id"]),
        ["customer_id"],
        "updated_at",
    )

    silver = build_silver_dataset(customers_clean, orders_clean)

    logger.info("Writing silver dataset")
    silver.write.mode("overwrite").partitionBy("order_month").parquet(
        curated_paths.uri("silver", "customer_orders")
    )

    logger.info("Job completed")


if __name__ == "__main__":
    main(sys.argv)