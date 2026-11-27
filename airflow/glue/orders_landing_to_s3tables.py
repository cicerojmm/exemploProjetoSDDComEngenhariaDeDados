"""Glue 5+ job for the normalized DMS orders example contract.

Reads Parquet CDC events from S3_SOURCE_URI. Expected columns:
order_id, order_created_at, order_total, order_status, updated_at, operation.
operation is I, U, or D. Adapt the reader/contract to the actual DMS output.
Deletes are retained as tombstones so stale replays cannot resurrect orders.
"""

import re
import sys

from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F

args = getResolvedOptions(
    sys.argv,
    [
        "JOB_NAME",
        "S3_SOURCE_URI",
        "TABLE_BUCKET_NAME",
        "NAMESPACE",
        "AWS_ACCOUNT_ID",
    ],
)

namespace = args["NAMESPACE"]
table_bucket = args["TABLE_BUCKET_NAME"]
if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", namespace):
    raise ValueError("NAMESPACE must be a simple SQL identifier")

catalog_id = f"{args['AWS_ACCOUNT_ID']}:s3tablescatalog/{table_bucket}"
spark = (
    SparkSession.builder.appName(args["JOB_NAME"])
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions",
    )
    .config("spark.sql.defaultCatalog", "s3tables")
    .config("spark.sql.catalog.s3tables", "org.apache.iceberg.spark.SparkCatalog")
    .config("spark.sql.catalog.s3tables.catalog-impl", "org.apache.iceberg.aws.glue.GlueCatalog")
    .config("spark.sql.catalog.s3tables.glue.id", catalog_id)
    .config("spark.sql.catalog.s3tables.warehouse", f"s3://{table_bucket}/warehouse/")
    .getOrCreate()
)

spark.sql(f"CREATE NAMESPACE IF NOT EXISTS s3tables.{namespace}")
target_table = f"s3tables.{namespace}.orders"

incoming = spark.read.parquet(args["S3_SOURCE_URI"])
required = {
    "order_id",
    "order_created_at",
    "order_total",
    "order_status",
    "updated_at",
    "operation",
}
missing = required.difference(incoming.columns)
if missing:
    raise ValueError(f"Input is missing required columns: {sorted(missing)}")

typed = incoming.select(
    F.col("order_id").cast("string").alias("order_id"),
    F.to_timestamp("order_created_at").alias("order_created_at"),
    F.col("order_total").cast("decimal(12,2)").alias("order_total"),
    F.upper(F.trim(F.col("order_status"))).alias("order_status"),
    F.to_timestamp("updated_at").alias("updated_at"),
    F.upper(F.trim(F.col("operation"))).alias("operation"),
)

invalid_base = typed.filter(
    F.col("order_id").isNull()
    | F.col("updated_at").isNull()
    | F.col("operation").isNull()
    | ~F.col("operation").isin("I", "U", "D")
)
invalid_payload = typed.filter(
    F.col("operation").isin("I", "U")
    & (
        F.col("order_created_at").isNull()
        | F.col("order_total").isNull()
        | F.col("order_status").isNull()
    )
)
if invalid_base.limit(1).count() or invalid_payload.limit(1).count():
    raise ValueError("Input contains invalid order CDC rows; refusing to publish")

# Exact repeats are harmless. Conflicting events for the same order and
# timestamp have no deterministic winner, so fail rather than guess.
typed = typed.dropDuplicates()
same_timestamp = (
    typed.groupBy("order_id", "updated_at")
    .count()
    .filter(F.col("count") > 1)
)
if same_timestamp.limit(1).count():
    raise ValueError("Conflicting CDC events share order_id and updated_at")

latest_per_order = Window.partitionBy("order_id").orderBy(F.col("updated_at").desc())
changes = (
    typed.withColumn("_row_number", F.row_number().over(latest_per_order))
    .filter(F.col("_row_number") == 1)
    .drop("_row_number")
)
changes.createOrReplaceTempView("orders_changes")

spark.sql(
    f"""CREATE TABLE IF NOT EXISTS {target_table} (
        order_id STRING,
        order_created_at TIMESTAMP,
        order_total DECIMAL(12, 2),
        order_status STRING,
        updated_at TIMESTAMP,
        operation STRING,
        is_deleted BOOLEAN
    ) USING iceberg"""
)

spark.sql(
    f"""MERGE INTO {target_table} AS target
    USING orders_changes AS changes
      ON target.order_id = changes.order_id
    WHEN MATCHED AND changes.updated_at > target.updated_at THEN UPDATE SET
      order_created_at = changes.order_created_at,
      order_total = changes.order_total,
      order_status = changes.order_status,
      updated_at = changes.updated_at,
      operation = changes.operation,
      is_deleted = (changes.operation = 'D')
    WHEN NOT MATCHED THEN INSERT (
      order_id, order_created_at, order_total, order_status,
      updated_at, operation, is_deleted
    ) VALUES (
      changes.order_id, changes.order_created_at, changes.order_total,
      changes.order_status, changes.updated_at, changes.operation,
      changes.operation = 'D'
    )"""
)
