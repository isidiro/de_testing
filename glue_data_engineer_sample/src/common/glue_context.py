from __future__ import annotations

from pyspark.sql import SparkSession

try:
    from awsglue.context import GlueContext  # type: ignore
except Exception:  # pragma: no cover - local fallback
    GlueContext = None  # type: ignore


def build_glue_context(app_name: str) -> tuple[SparkSession, object | None]:
    spark = SparkSession.builder.appName(app_name).getOrCreate()
    if GlueContext is None:
        return spark, None
    return spark, GlueContext(spark.sparkContext)
