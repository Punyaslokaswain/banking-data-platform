# Banking Snowflake Data Platform

An end-to-end ELT project using synthetic banking data, Snowflake, dbt, and Airflow. Python-generated CSV files are loaded into Snowflake, transformed through layered dbt models, and orchestrated with an Airflow DAG.

## Architecture

<img width="1800" height="900" alt="image" src="https://github.com/user-attachments/assets/cf401835-b619-44ab-b95e-274291fa64c5" />


Snowflake stores the banking source and analytics data. Airflow’s local metadata database tracks workflow runs; it does not store banking records.

## Technology

- Snowflake: raw data, transformations, and analytics tables
- dbt Core with the Snowflake adapter: SQL models, snapshots, and documentation
- Apache Airflow: manual orchestration of ingestion, dbt models, and snapshots
- Python: deterministic synthetic customer, account, and transaction files
- Docker Compose: local Airflow environment

## Data layers

| Layer | Example location | Purpose |
|---|---|---|
| Raw | `BANKING_DB.RAW` | Source-shaped customer, account, and transaction data |
| Staging | `BANKING_DB.DEV_STAGING` | Cleaned and deduplicated source models |
| Intermediate | `BANKING_DB.DEV_INTERMEDIATE` | Transactions enriched with account and customer context |
| Marts | `BANKING_DB.DEV_MARTS` | Dimensions and business-facing fact tables |
| Snapshots | `BANKING_DB.DEV_SNAPSHOTS` | Historical customer attribute changes |

## Analytics models

- `DIM_CUSTOMER`: customer dimension
- `DIM_ACCOUNT`: account dimension enriched with customer details
- `FCT_TRANSACTIONS`: transaction-level fact table
- `FCT_DAILY_ACCOUNT_ACTIVITY`: daily transaction counts and posted movement by account
- `FCT_TRANSACTION_ALERTS`: synthetic review queue for failed, reversed, and high-value transactions
- `CUSTOMER_HISTORY`: timestamp-based dbt snapshot

The transaction alert model uses simple example rules over synthetic data. It is not a fraud detection system. Transfer direction is not present in the generated data, so transfers are reported separately from known net movement.

## Screenshots

### Airflow DAG

<img width="1885" height="899" alt="image" src="https://github.com/user-attachments/assets/e287ec6d-a6fd-4fc4-a23e-1a8f3de11183" />


### Successful Airflow run

<img width="1835" height="899" alt="image" src="https://github.com/user-attachments/assets/5089369a-44b3-4cf0-958f-a6076ce35a8d" />



### dbt lineage
<img width="1817" height="469" alt="image" src="https://github.com/user-attachments/assets/774533b2-ef93-4a5a-9403-5b710d356b3a" />


### dbt documentation catalog

<img width="1915" height="914" alt="image" src="https://github.com/user-attachments/assets/f371ccf2-6c51-47c6-bfd8-9ead45ab1c20" />


### Snowflake output

<img width="1856" height="685" alt="image" src="https://github.com/user-attachments/assets/c0dda828-2d85-4519-b0ae-ff10654e7a4a" />


## Run locally

### 1. Create Snowflake objects

Run `ingestion/create_snowflake_objects.sql` in a Snowflake worksheet. It creates `BANKING_DB`, the `RAW`, `STAGING`, and `MARTS` schemas, the CSV file format, an internal stage, and raw tables.

### 2. Configure local credentials

Copy `.env.example` to `.env` and fill in your Snowflake connection values. Keep `.env` and `dbt/banking_analytics/profiles.yml` out of Git. The dbt profile should read its connection values from environment variables rather than contain credentials directly.

### 3. Generate synthetic files

```powershell
python data_generator\generate_banking_data.py --output-dir data\sample
```

### 4. Build the Airflow image and start Airflow

```powershell
docker build -f airflow/Dockerfile -t banking-airflow:local .
docker compose up -d
```

Find the initial Airflow login password in the startup logs:

```powershell
docker compose logs airflow
```

Open `http://localhost:8080`, enable `banking_snowflake_pipeline`, and trigger it manually. The DAG runs the raw loader, dbt models, and customer snapshot in sequence.

### 5. Generate and view dbt docs

```powershell
docker compose exec airflow /home/airflow/dbt-venv/bin/dbt docs generate --project-dir /opt/airflow/dbt/banking_analytics --profiles-dir /opt/airflow/dbt/banking_analytics
```

Serve the generated files locally:

```powershell
cd dbt\banking_analytics\target
python -m http.server 8081
```

Open `http://localhost:8081` to browse the model catalog and lineage.

## Repository structure

```text
airflow/dags/                 Airflow pipeline DAG
data_generator/               Synthetic banking data generator
dbt/banking_analytics/models/  Staging, intermediate, and mart models
dbt/banking_analytics/snapshots/ Customer history snapshot
ingestion/                    Snowflake setup SQL and raw loader
docs/images/                  README screenshots
```

All records are synthetic and intended for learning and interview practice.
