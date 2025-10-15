import sys
import argparse
from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, to_date, year, month, dayofmonth

# Glue passes args via getResolvedOptions in prod; argparse helps local testing.
def get_args():
    # Try Glue style first
    try:
        args = getResolvedOptions(sys.argv, ['RAW_BUCKET', 'CURATED_BUCKET', 'DB_NAME'])
        return args['RAW_BUCKET'], args['CURATED_BUCKET'], args['DB_NAME']
    except Exception:
        parser = argparse.ArgumentParser()
        parser.add_argument("--RAW_BUCKET", required=True)
        parser.add_argument("--CURATED_BUCKET", required=True)
        parser.add_argument("--DB_NAME", required=True)
        a = parser.parse_args()
        return a.RAW_BUCKET, a.CURATED_BUCKET, a.DB_NAME

def main():
    raw_bucket, curated_bucket, db_name = get_args()

    spark = SparkSession.builder.appName("orders_etl").getOrCreate()

    # Read raw CSV (partitioned by ingest_dt)
    raw_path = f"s3://{raw_bucket}/orders/"
    df = (
        spark.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(raw_path)
    )

    # Basic cleanup + typed columns
    df_t = (
        df
        .withColumn("order_date", to_date(col("order_date"), "yyyy-MM-dd"))
        .withColumn("order_year", year(col("order_date")))
        .withColumn("order_month", month(col("order_date")))
        .withColumn("order_day", dayofmonth(col("order_date")))
        .withColumn("revenue", col("revenue").cast("double"))
        .withColumn("quantity", col("quantity").cast("int"))
    )

    # Write curated as partitioned Parquet
    out_path = f"s3://{curated_bucket}/orders_parquet/"
    (
        df_t.write
        .mode("overwrite")
        .partitionBy("order_year", "order_month")
        .parquet(out_path)
    )

    # (Optional) Create/Update Glue Data Catalog table from Spark (Athena will use crawler too)
    # spark.sql(f"CREATE DATABASE IF NOT EXISTS {db_name}")

    spark.stop()

if __name__ == "__main__":
    main()