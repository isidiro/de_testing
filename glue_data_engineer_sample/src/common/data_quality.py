from pyspark.sql import DataFrame, Window
from pyspark.sql import functions as F


def drop_null_keys(df: DataFrame, key_columns: list[str]) -> DataFrame:
    condition = None
    for column in key_columns:
        expr = F.col(column).isNotNull()
        condition = expr if condition is None else condition & expr
    return df.filter(condition) if condition is not None else df


def deduplicate(df: DataFrame, partition_columns: list[str], order_column: str) -> DataFrame:
    window = Window.partitionBy(*partition_columns).orderBy(F.col(order_column).desc())
    return (
        df.withColumn("_rn", F.row_number().over(window))
        .filter(F.col("_rn") == 1)
        .drop("_rn")
    )
