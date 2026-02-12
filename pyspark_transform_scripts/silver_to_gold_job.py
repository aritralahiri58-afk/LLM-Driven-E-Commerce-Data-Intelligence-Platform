from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, sum, countDistinct, avg, to_date
)

spark = SparkSession.builder.appName("SilverToGold").getOrCreate()

SILVER_BASE = "s3://ecommerce-data-aritra/silver"
GOLD_BASE = "s3://ecommerce-data-aritra/gold"

# ---------- READ SILVER ----------
users_df = spark.read.parquet(f"{SILVER_BASE}/users")
products_df = spark.read.parquet(f"{SILVER_BASE}/products")
sales_df = spark.read.parquet(f"{SILVER_BASE}/sales")

# Convert event_time to date
sales_df = sales_df.withColumn(
    "date", to_date(col("event_time"))
)

# ---------- 1. DAILY SALES BY CATEGORY ----------
sales_products = sales_df.join(
    products_df,
    on="product_id",
    how="inner"
)

daily_sales_by_category = sales_products.groupBy(
    "date", "category"
).agg(
    countDistinct("transaction_id").alias("total_orders"),
    sum("quantity").alias("total_quantity"),
    sum("total_amount").alias("total_revenue")
)

daily_sales_by_category.write.mode("overwrite").parquet(
    f"{GOLD_BASE}/daily_sales_by_category"
)

# ---------- 2. CUSTOMER LIFETIME METRICS ----------
sales_users = sales_df.join(
    users_df,
    on="user_id",
    how="inner"
)

customer_lifetime_metrics = sales_users.groupBy(
    "user_id", "city"
).agg(
    countDistinct("transaction_id").alias("total_orders"),
    sum("quantity").alias("total_quantity"),
    sum("total_amount").alias("total_spend"),
    avg("total_amount").alias("avg_order_value")
)

customer_lifetime_metrics.write.mode("overwrite").parquet(
    f"{GOLD_BASE}/customer_lifetime_metrics"
)

# ---------- 3. CITY LEVEL SALES ----------
city_level_sales = sales_users.groupBy(
    "city"
).agg(
    countDistinct("transaction_id").alias("total_orders"),
    sum("total_amount").alias("total_revenue")
)

city_level_sales.write.mode("overwrite").parquet(
    f"{GOLD_BASE}/city_level_sales"
)

spark.stop()
