import json
import boto3
from datetime import date
import os


BUCKET = "ecommerce-data-aritra"
INGEST_DATE = date.today().isoformat()
REGION = "us-east-1"

s3 = boto3.client(
    "s3",
    region_name=REGION,
)

files = {
    "users": f"D:/Advanced Data Engineering Project/ecommerce-project/data/users.json",
    "products": f"D:/Advanced Data Engineering Project/ecommerce-project/data/products.json",
    "sales": f"D:/Advanced Data Engineering Project/ecommerce-project/data/sales.json"
}

for dataset, local_path in files.items():
    file_name = os.path.basename(local_path)
    s3_key = f"bronze/{dataset}/ingest_date={INGEST_DATE}/{file_name}"
    s3.upload_file(local_path, BUCKET, s3_key)
    print(f"Uploaded dataset -> {s3_key}")