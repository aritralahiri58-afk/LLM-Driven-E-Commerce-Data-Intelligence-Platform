import sys
from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from pyspark.sql.types import (
    StructType, StructField,
    StringType, IntegerType, DoubleType
    )
    
spark = SparkSession.builder.appName("BronzeToSilver").getOrCreate()

BRONZE_BASE = "s3://ecommerce-data-aritra/bronze"
SILVER_BASE = "s3://ecommerce-data-aritra/silver"

#--------------SCHEMA---------------(StructField("name", datatype, Null values there or not, metadata(optional)))
user_schema = StructType([
    StructField("user_id", StringType(), False),
    StructField("name", StringType(), True),
    StructField("email", StringType(), True),
    StructField("city", StringType(), True),
    StructField("created_at", StringType(), True)
    ])
    
products_schema = StructType([
    StructField("product_id", StringType(), False),
    StructField("category", StringType(), True),
    StructField("price", DoubleType(), True)
    ])
    
sales_schema = StructType([
    StructField("transaction_id", StringType(), False),
    StructField("user_id", StringType(), False),
    StructField("product_id", StringType(), False),
    StructField("quantity", IntegerType(), True),
    StructField("total_amount", DoubleType(), True),
    StructField("event_time", StringType(), True)
    ])
    
#-----------USERS DATAFRAME---------------
user_df = spark.read.schema(user_schema).json(f"{BRONZE_BASE}/users/")
user_df = user_df.dropDuplicates(["user_id"])

user_df.write.mode("overwrite").parquet(f"{SILVER_BASE}/users")

#-----------PRODUCTS DATAFRAME---------------
product_df = spark.read.schema(products_schema).json(f"{BRONZE_BASE}/products/")
product_df = product_df.dropDuplicates(["product_id"])

product_df.write.mode("overwrite").parquet(f"{SILVER_BASE}/products")

#-----------SALES DATAFRAME---------------
sales_df = spark.read.schema(sales_schema).json(f"{BRONZE_BASE}/sales/")
sales_df = sales_df.dropDuplicates(["transaction_id"])

sales_df = sales_df.filter(
    col("quantity").isNotNull() & col("total_amount").isNotNull()
    )
sales_df.write.mode("overwrite").parquet(f"{SILVER_BASE}/sales")

spark.stop()

