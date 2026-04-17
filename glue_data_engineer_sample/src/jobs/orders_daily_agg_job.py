from __future__ import annotations

import sys
from pyspark.sql import functions as F

from common.config import load_config
from common.glue_context import build_glue_context
from common.logger import get_logger
from common.s3_paths import S3Paths


def main(argv: list[str]) -> None:
    args = {argv[i].replace("--", ""): argv[i + 1] for i in range(1, len(argv) - 1, 2) if argv[i].startswith("--")}
    env = args.get("ENV", "dev")
    app_name = args.get("JOB_NAME", "orders_daily_agg")
    target_bucket = args.get("target_bucket", "sample-curated-dev")
    curated_prefix = args.get("curated_prefix", "curated")

    config = load_config(env)
    logger = get_logger(app_name, config.log_level)
    spark, _ = build_glue_context(app_name)

    silver_paths = S3Paths(target_bucket, curated_prefix)
    silver = spark.read.parquet(silver_paths.uri("silver", "customer_orders"))

    agg = (
        silver.groupBy("order_date", "country")
        .agg(
            F.countDistinct("order_id").alias("order_count"),
            F.sum("order_amount").alias("total_revenue"),
            F.avg("order_amount").alias("avg_order_value"),
        )
        .withColumn("load_date", F.current_date())
    )

    logger.info("Writing gold dataset")
    agg.write.mode("overwrite").parquet(silver_paths.uri("gold", "daily_order_metrics"))
    logger.info("Job completed")


if __name__ == "__main__":
    main(sys.argv)
