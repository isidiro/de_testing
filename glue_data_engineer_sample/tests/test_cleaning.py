from datetime import datetime

from pyspark.sql import SparkSession

from jobs.customer_orders_silver_job import clean_customers, clean_orders


def spark():
    return SparkSession.builder.master("local[1]").appName("tests").getOrCreate()


def test_clean_customers():
    s = spark()
    df = s.createDataFrame(
        [
            ("c1", " Alice ", "ALICE@EXAMPLE.COM", "in", datetime(2026, 1, 1, 10, 0, 0)),
        ],
        ["customer_id", "customer_name", "email", "country", "updated_at"],
    )
    out = clean_customers(df).collect()[0]
    assert out["customer_name"] == "Alice"
    assert out["email"] == "alice@example.com"
    assert out["country"] == "IN"


def test_clean_orders():
    s = spark()
    df = s.createDataFrame(
        [
            ("o1", "c1", "2026-01-01", 100.5, "new", datetime(2026, 1, 1, 11, 0, 0)),
        ],
        ["order_id", "customer_id", "order_date", "order_amount", "status", "updated_at"],
    )
    out = clean_orders(df).collect()[0]
    assert out["status"] == "NEW"
    assert str(out["order_amount"]) == "100.5"
