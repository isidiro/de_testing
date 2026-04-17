from pyspark.sql.types import StructField, StructType, StringType, DoubleType, TimestampType, DateType

CUSTOMER_SCHEMA = StructType([
    StructField("customer_id", StringType(), True),
    StructField("customer_name", StringType(), True),
    StructField("email", StringType(), True),
    StructField("country", StringType(), True),
    StructField("updated_at", TimestampType(), True),
])

ORDER_SCHEMA = StructType([
    StructField("order_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("order_date", DateType(), True),
    StructField("order_amount", DoubleType(), True),
    StructField("status", StringType(), True),
    StructField("updated_at", TimestampType(), True),
])
