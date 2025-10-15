# Glue → Athena → QuickSight: Mini Pipeline

This project ingests a tiny orders CSV to S3 (raw), catalogs it with a Glue Crawler, 
transforms it to partitioned Parquet with a Glue Job (curated), queries it with Athena, 
and visualizes it in QuickSight.

Glue (ETL) → Data Catalog (Crawler) → Athena (SQL) → QuickSight (dashboards)


## What you'll create
- 2 S3 buckets: `<prefix>-raw` and `<prefix>-curated`
- Glue Database, Crawler (for raw and curated), and ETL Job (PySpark)
- Athena workgroup + query results location
- (Manual) QuickSight dataset & dashboard

> Estimated cost: a few cents or $0 for a tiny run on Glue 4.0 with 0.0625 DPU/h increments (per-account min charges may apply). 
> Delete resources when done.

---

## Prereqs
- AWS account with admin or equivalent permissions
- AWS CLI configured
- Region set (e.g., `us-east-1`)
- QuickSight Enterprise or Standard subscription enabled in your account (for the last step)

Set variables:
```bash
export PROJECT_PREFIX=elia-demo
export AWS_REGION=us-east-1
```

### Deploy infra
```
aws cloudformation deploy \
  --template-file infra/cloudformation.yaml \
  --stack-name ${PROJECT_PREFIX}-glue-athena \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides ProjectPrefix=${PROJECT_PREFIX}

# load sample data
RAW_BUCKET=$(aws cloudformation describe-stacks \
  --stack-name ${PROJECT_PREFIX}-glue-athena \
  --query "Stacks[0].Outputs[?OutputKey=='RawBucket'].OutputValue" \
  --output text)

aws s3 cp data/orders.csv s3://${RAW_BUCKET}/orders/ingest_dt=2025-10-01/

# Crawl RAW 
RAW_CRAWLER=$(aws cloudformation describe-stacks \
  --stack-name ${PROJECT_PREFIX}-glue-athena \
  --query "Stacks[0].Outputs[?OutputKey=='RawCrawlerName'].OutputValue" \
  --output text)

aws glue start-crawler --name "${RAW_CRAWLER}"
aws glue get-crawler --name "${RAW_CRAWLER}" --query "Crawler.State"
# Wait until it returns 'READY' and LastCrawl.Status is 'SUCCEEDED'



# Run the GLUE ETL job
GLUE_JOB=$(aws cloudformation describe-stacks \
  --stack-name ${PROJECT_PREFIX}-glue-athena \
  --query "Stacks[0].Outputs[?OutputKey=='GlueJobName'].OutputValue" \
  --output text)

aws glue start-job-run --job-name "${GLUE_JOB}"
# (Optional) poll status:
aws glue get-job-runs --job-name "${GLUE_JOB}" --query "JobRuns[0].JobRunState"


# Crawl curated
CURATED_CRAWLER=$(aws cloudformation describe-stacks \
  --stack-name ${PROJECT_PREFIX}-glue-athena \
  --query "Stacks[0].Outputs[?OutputKey=='CuratedCrawlerName'].OutputValue" \
  --output text)

aws glue start-crawler --name "${CURATED_CRAWLER}"
```

## Visualize in QuickSight (manual steps)
	1.	Open QuickSight → Datasets → New dataset → Athena.
	2.	Choose the WorkGroup and Database from the stack outputs.
	3.	Select orders_curated. Import to SPICE for faster dashboards.
	4.	Create an Analysis:
	•	Visual 1: Bar chart — order_date (by month) vs revenue.
	•	Visual 2: Pie/Donut — category share by revenue.
	•	Visual 3: Table — customer_id, order_id, revenue, order_date.
	5.	Save the Analysis, then Publish dashboard.

##  Tear down
```
aws cloudformation delete-stack --stack-name ${PROJECT_PREFIX}-glue-athena
```


# Run sequence (condensed)
	1.	Deploy CFN → creates buckets, Glue DB, crawlers, job, Athena WG

	2.	Upload glue_job.py to s3://<raw-bucket>/_scripts/

	3.	Load CSV to s3://<raw-bucket>/orders/ingest_dt=2025-10-01/

	4.	Run Raw Crawler → creates orders_raw table

	5.	Run Glue Job → writes Parquet to curated bucket

	6.	Run Curated Crawler → creates/updates orders_curated table

	7.	Query with Athena (workgroup output set by stack)

	8.	Visualize in QuickSight (Athena dataset → SPICE → visuals)



⸻

🧠 AWS Data Engineering & Visualization Project

Glue → Athena → QuickSight pipeline (Serverless Data Lake Demo)

⸻

🏗️ What This Project Does

This project builds a serverless data analytics pipeline that automatically:
	1.	Ingests sample CSV data (orders) into an S3 data lake (raw zone).
	2.	Uses AWS Glue Crawler to detect schema and register tables in the Glue Data Catalog.
	3.	Transforms the raw data into partitioned Parquet files via a Glue ETL PySpark job (curated zone).
	4.	Enables SQL analytics using Athena.
	5.	Visualizes results interactively in QuickSight dashboards.

It’s an end-to-end example of how data engineers and solution architects automate data ingestion, transformation, and visualization in a modern AWS analytics stack — without provisioning servers or managing clusters.

⸻

🧩 Why This Project Matters
```
Skill	| Why It’s Important
Serverless ETL (Glue) -	Core for data engineers and architects designing pipelines with minimal ops.

Schema Cataloging -	Real-world systems need metadata governance for data discovery and consistency.

Athena SQL Layer -	Queries directly from S3 — essential for ad-hoc analytics and cost-efficient exploration.

Visualization -	Demonstrates value delivery to business stakeholders via dashboards, not raw tables.

End-to-End Integration - Ties together S3, Glue, Athena, and QuickSight — a foundational AWS data lake pattern.
```

⸻

💼 Interview Talking Points

Use this project to demonstrate your applied understanding in interviews for:
- Solutions Architect / Data Engineer / AI PM / TPM roles
- AWS Data Lake or BI modernization projects


✅ You Can Say:

“I built a small-scale Glue → Athena → QuickSight pipeline that demonstrates how raw S3 data can be automatically crawled, transformed into Parquet, queried via Athena, and visualized in QuickSight — similar to how enterprises build governed data lakes. I also implemented Glue Crawlers for schema discovery and partitioned Parquet output for query efficiency.”

💬 Keywords to Mention:
- Data Lake, ETL, Glue Crawler, PySpark, Parquet, Partitioning
- Athena Federated Query, QuickSight SPICE, Serverless Analytics
- Cost optimization, Schema governance, End-to-end data flow

⸻

🧠 Learning Focus Areas
```
Layer	| Tool	| What You’ll Learn
Storage	- S3 - Organizing data into raw and curated zones

Metadata - Glue Catalog - Schema discovery and auto table creation

Transformation - Glue ETL (PySpark) -	Converting CSV to partitioned Parquet

Querying - Athena - Serverless SQL on S3, partition pruning

Visualization - QuickSight - Dashboarding from Athena datasets
```

⸻

⚙️ Architecture Overview
```
Flow:
S3 (Raw) → Glue Crawler → Glue ETL → S3 (Curated) → Glue Catalog → Athena → QuickSight

Key Concepts:
	•	Raw Zone: Unprocessed CSV data uploaded directly to S3.
	•	Curated Zone: Cleaned and partitioned Parquet data optimized for analytics.
	•	Schema Evolution: Crawlers keep metadata in sync as data evolves.
	•	Query Layer: Athena executes SQL queries directly on Parquet files.
	•	Visualization Layer: QuickSight connects to Athena for live dashboards.


⸻

📦 Components
```
Component	Description
infra/cloudformation.yaml	Creates S3 buckets, Glue database, crawlers, ETL job, and Athena workgroup
glue/glue_job.py	PySpark script for CSV → Parquet transformation and partitioning
data/orders.csv	Sample order dataset
athena/queries.sql	Example Athena queries for analysis
README.md	This documentation file
```

⸻

🧪 Use Cases
	1.	Retail analytics – analyze orders, revenue trends, and category performance.
	2.	Data lake modernization demo – show how to automate ingestion & schema registration.
	3.	BI dashboard prototyping – use QuickSight for fast KPI visualization.
	4.	Cost optimization practice – understand how partitioning reduces Athena query costs.
	5.	Cloud interview portfolio – demonstrate practical AWS data pipeline experience.

⸻

🔍 Example Queries (Athena)

-- Revenue by Category
SELECT category, SUM(revenue) AS total_revenue
FROM orders_curated
GROUP BY category
ORDER BY total_revenue DESC;

-- Daily Revenue Trend
SELECT order_date, SUM(revenue) AS revenue
FROM orders_curated
GROUP BY order_date
ORDER BY order_date;

-- Country Distribution
SELECT country, SUM(revenue) AS revenue, COUNT(DISTINCT customer_id) AS customers
FROM orders_curated
GROUP BY country
ORDER BY revenue DESC;


⸻

📊 Example QuickSight Visuals

Visual | Description
Bar chart - Revenue by category
Line chart - Revenue over time
Donut chart - Sales share by country
Table - Customer-level revenue details


⸻

🧰 Setup Overview

1. Deploy CloudFormation

aws cloudformation deploy \
  --template-file infra/cloudformation.yaml \
  --stack-name elia-glue-pipeline \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides ProjectPrefix=elia-demo

2. Upload Script & Data

aws s3 cp glue/glue_job.py s3://<raw-bucket>/_scripts/
aws s3 cp data/orders.csv s3://<raw-bucket>/orders/ingest_dt=2025-10-01/

3. Run Crawlers & Job

aws glue start-crawler --name <raw-crawler>
aws glue start-job-run --job-name <glue-job>
aws glue start-crawler --name <curated-crawler>

4. Query in Athena → Visualize in QuickSight

⸻

🧱 Future Extensions

Area - Ideas
Automation - Add Step Functions to orchestrate ingestion → ETL → dashboard refresh

Data Quality - Integrate Glue Data Quality or Deequ

Streaming - Add Kinesis Firehose for real-time ingestion

Partition Projection - Replace crawlers for faster table discovery

Cost Tracking - Monitor Athena query costs via CloudWatch metrics
⸻

🧠 Summary

This project teaches how to build and explain an end-to-end AWS analytics pipeline:
	•	Zero servers, minimal cost
	•	Glue for ETL + metadata management
	•	Athena for SQL queries
	•	QuickSight for visualization

It’s the kind of project that demonstrates architectural thinking, AWS fluency, and hands-on data problem-solving — perfect for interviews or portfolio showcasing.

⸻
