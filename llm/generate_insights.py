import os
import pandas as pd
import boto3
from io import BytesIO
from openai import OpenAI

# ────────────────────────────────────────────────
# CONFIG
# ────────────────────────────────────────────────

BUCKET = "ecommerce-data-aritra"

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    raise RuntimeError("OPENAI_API_KEY environment variable is not set")

client = OpenAI(api_key=OPENAI_API_KEY)

s3 = boto3.client("s3")

# ────────────────────────────────────────────────
# READ GOLD DATA FROM S3
# ────────────────────────────────────────────────

def read_parquet_from_s3(prefix: str) -> pd.DataFrame:
    response = s3.list_objects_v2(
        Bucket=BUCKET,
        Prefix=prefix
    )

    parquet_files = [
        obj["Key"]
        for obj in response.get("Contents", [])
        if obj["Key"].endswith(".parquet")
    ]

    if not parquet_files:
        raise RuntimeError(f"No parquet files found under {prefix}")

    key = parquet_files[0]
    print(f"Reading data from s3://{BUCKET}/{key}")

    obj = s3.get_object(Bucket=BUCKET, Key=key)
    return pd.read_parquet(BytesIO(obj["Body"].read()))

# ────────────────────────────────────────────────
# PROMPT
# ────────────────────────────────────────────────

def build_prompt(df: pd.DataFrame, context: str) -> str:
    snapshot = df.head(10).to_string(index=False)

    return f"""
You are a senior business analyst.

Context:
{context}

Data snapshot (first 10 rows):
{snapshot}

Task:
Generate exactly 3 concise business insights.

Guidelines:
- Focus on trends, risks, and opportunities
- Use bullet points
- Be clear and actionable
""".strip()

# ────────────────────────────────────────────────
# CALL OPENAI
# ────────────────────────────────────────────────

def call_llm(prompt: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.4,
        max_tokens=300
    )

    return response.choices[0].message.content.strip()

# ────────────────────────────────────────────────
# SAVE RESULT TO S3
# ────────────────────────────────────────────────

def store_insight(name: str, text: str):
    key = f"llm-insights/{name}.txt"
    s3.put_object(
        Bucket=BUCKET,
        Key=key,
        Body=text.encode("utf-8"),
        ContentType="text/plain"
    )
    print(f"Saved insight to s3://{BUCKET}/{key}")

# ────────────────────────────────────────────────
# MAIN
# ────────────────────────────────────────────────

def main():
    df = read_parquet_from_s3("gold/daily_sales_by_category/")
    prompt = build_prompt(
        df,
        "Daily category-level sales performance"
    )

    insight = call_llm(prompt)
    store_insight("daily_sales_summary", insight)

    print("\nGenerated Insight:")
    print("-" * 60)
    print(insight)
    print("-" * 60)

if __name__ == "__main__":
    main()
