
#  LLM-Driven E-Commerce Data Intelligence Platform

An end-to-end Data Engineering pipeline that ingests raw e-commerce data, transforms it using Spark (AWS Glue), builds analytics-ready datasets (Gold layer), and generates natural-language business insights using an LLM.

This project simulates a **modern lakehouse + LLM architecture** used in production data platforms.

---

## Architecture Overview

```
Local Data Generation
        ↓
S3 Bronze Layer (Raw JSON, partitioned by ingest_date)
        ↓
AWS Glue (Spark) → Silver Layer (Cleaned, Parquet)
        ↓
AWS Glue (Spark) → Gold Layer (Business Aggregates)
        ↓
Python Service → OpenAI API
        ↓
S3 LLM Insights (Persisted Summaries)
```

---

## Data Layers

### Bronze (Raw Layer)

* Stored in S3
* JSON format
* Partitioned by `ingest_date`
* Immutable
* No transformations

Example:

```
s3://ecommerce-data-aritra/bronze/users/ingest_date=YYYY-MM-DD/
```

---

### Silver (Clean Layer)

* Processed via AWS Glue (Spark)
* Enforced schema
* Deduplicated records
* Null validation
* Stored as Parquet

Purpose:

> Clean, trusted data ready for analytics

---

### Gold (Business Layer)

Business-ready aggregated tables:

1. `daily_sales_by_category`
2. `customer_lifetime_metrics`
3. `city_level_sales`

These tables:

* Resolve joins
* Reduce scan cost
* Are optimized for BI, ML, and LLM consumption

Stored in:

```
s3://ecommerce-data-aritra/gold/
```

---

## LLM Insight Layer

Gold-level aggregates are consumed by a lightweight Python service that:

* Reads Parquet from S3
* Builds structured business prompts
* Calls OpenAI API (`gpt-4o-mini`)
* Persists insights back to S3

Outputs stored in:

```
s3://ecommerce-data-aritra/llm-insights/
```

### Why LLM is after Gold?

LLMs are used for:

* Interpretation
* Narrative insight generation
* Business explanation

LLMs are **not used for data transformation**.

---

## Daily Production Orchestration (Airflow Design)

In production, this pipeline would be orchestrated using **Apache Airflow**.

### DAG Structure

```
ingest_to_bronze
        ↓
glue_bronze_to_silver
        ↓
glue_silver_to_gold
        ↓
generate_llm_insights
```

### Airflow Responsibilities

* Dependency management
* Retries
* SLA monitoring
* Logging
* Backfills

### Why Airflow?

Airflow orchestrates tasks.
Spark (Glue) performs data processing.
Python performs LLM inference.

---

## Tech Stack

| Layer                  | Technology         |
| ---------------------- | ------------------ |
| Ingestion              | Python, boto3      |
| Storage                | AWS S3             |
| Processing             | AWS Glue (Spark)   |
| Format                 | Parquet            |
| Analytics              | Spark Aggregations |
| LLM                    | OpenAI API         |
| Orchestration (Design) | Apache Airflow     |

---

## Key Engineering Decisions

### Spark on AWS Glue

* Managed Spark
* No local Spark dependency issues
* Production-realistic execution

### Parquet over JSON

* Columnar
* Compressed
* Predicate pushdown
* Lower scan cost

### LLM After Gold

* Reduced token usage
* Deterministic prompts
* Cost control
* Clear separation of concerns

---

## Challenges Faced & Solutions

### Databricks Community Edition Limitations

* No external S3 access on serverless compute
* JVM config injection restricted
* Pivoted to AWS Glue (Spark-native)

**Outcome:** Production-grade Spark execution using Glue.

---

### Hugging Face API Deprecations

* Legacy inference endpoint removed
* Free-tier model availability inconsistent
* Router-based API required model compatibility

**Outcome:** Migrated to OpenAI API for reliability.

---

### OpenAI Quota / Billing Constraints

* Encountered quota limit error (429)
* Added billing cap and token control
* Implemented cost-aware prompting

---

## Cost Awareness

* LLM consumes Gold aggregates only
* Token limits enforced
* Outputs persisted to avoid recomputation
* Monthly API spending capped

---

## Future Enhancements

* Add Redshift as serving layer for BI
* Implement real Airflow DAG
* Add CI/CD pipeline
* Add ML forecasting using Spark MLlib
* Implement schema evolution handling
* Introduce incremental processing

---

## This project demonstrates:

* End-to-end lakehouse architecture
* Spark-based distributed processing
* Schema enforcement & deduplication
* Business-level aggregation design
* LLM integration for insight generation
* Production-ready orchestration design
* Cost-aware architecture decisions

---

# What This Project Signals

* Strong Data Engineering fundamentals
* Understanding of Spark & AWS ecosystem
* Awareness of production constraints
* Ability to adapt to platform limitations
* Integration of modern LLM workflows responsibly

---

# Author

Aritra Lahiri
Data Engineering | Spark | AWS | LLM Systems

---

