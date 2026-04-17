# Pure-Function Rule

## The rule

Business logic lives in `DataFrame → DataFrame` functions. The `main()` entry point and `build_glue_context()` contain no logic — only wiring.

## Why

- Pure functions are testable without a GlueContext or AWS credentials.
- `main()` is hard to unit-test because it reads from S3 and requires a running Spark session with specific paths.
- Keeping logic in pure functions means every transform can be tested with `spark.createDataFrame(...)` locally.

## Correct pattern

```python
# Pure function — testable in isolation
def clean_customers(df: DataFrame) -> DataFrame:
    return df.select(
        F.col("customer_id").cast("string"),
        F.trim(F.col("customer_name")).alias("customer_name"),
        F.lower(F.trim(F.col("email"))).alias("email"),
        F.upper(F.trim(F.col("country"))).alias("country"),
        F.col("updated_at").cast("timestamp"),
    )

# main() — wiring only, no logic
def main(argv):
    ...
    customers = spark.read.schema(CUSTOMER_SCHEMA).parquet(raw_paths.uri("customers"))
    customers_clean = deduplicate(drop_null_keys(clean_customers(customers), ["customer_id"]), ["customer_id"], "updated_at")
    customers_clean.write.mode("overwrite").parquet(curated_paths.uri("silver", "customers"))
```

## Incorrect pattern

```python
# WRONG — logic inside main()
def main(argv):
    ...
    customers = spark.read.parquet(...)
    customers = customers.withColumn("email", F.lower(F.trim(F.col("email"))))  # ← logic here
    customers.write.parquet(...)
```

## GlueContext adapter rule

`build_glue_context()` in `src/common/glue_context.py` must remain a thin adapter:
- It creates the `SparkSession` and optionally wraps it in `GlueContext`.
- It must not filter, transform, or inspect any data.
- The `try/except` import fallback must be preserved so the code runs locally without `awsglue` installed.

## Aggregation jobs

The same rule applies to aggregation jobs. Extract the aggregation logic:

```python
# Pure function
def aggregate_daily(df: DataFrame) -> DataFrame:
    return (
        df.groupBy("order_date", "country")
        .agg(
            F.countDistinct("order_id").alias("order_count"),
            F.sum("order_amount").alias("total_revenue"),
            F.avg("order_amount").alias("avg_order_value"),
        )
        .withColumn("load_date", F.current_date())
    )
```

Note: `orders_daily_agg_job.py` currently embeds this logic in `main()` — this is a known gap. New jobs must not repeat this pattern.
