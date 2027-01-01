# Banking Snowflake Pipeline

An interview-ready ELT project for synthetic banking data. Snowflake is the only database: generated files land in Snowflake RAW, dbt builds cleaned models and marts in the same warehouse, and Airflow orchestrates the pipeline.

## Architecture

```text
Python/Faker generator -> CSV files -> Snowflake stage + RAW tables
                                             |
                                  dbt staging -> dbt marts
                                             ^
                                       Airflow DAG
```

## Project status

- [x] Phase 1: project foundation, synthetic data generator, Snowflake RAW DDL
- [ ] Phase 2: Snowflake file upload and idempotent RAW load
- [ ] Phase 3: dbt staging models, tests, and snapshots
- [ ] Phase 4: dbt analytics marts
- [ ] Phase 5: Airflow orchestration
- [ ] Phase 6: documentation, CI, and interview walkthrough

## Quick start: generate sample files

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python data_generator\generate_banking_data.py --output-dir data\sample --customers 100 --accounts 150 --transactions 1000
```

Files are deterministic with the default seed. Use `--seed` to generate a different repeatable dataset.

## Snowflake setup

Run `ingestion/create_snowflake_objects.sql` in a Snowflake worksheet. It creates `BANKING_DB` with `RAW`, `STAGING`, and `MARTS` schemas, CSV file format, an internal stage, and raw tables. No local database is used.

## Security

Never commit Snowflake passwords, private keys, account identifiers, or real customer data. `.env.example` documents the expected variable names only.

## Data model

- `CUSTOMERS`: synthetic customer profile and update timestamp
- `ACCOUNTS`: account ownership, type, status, and opening timestamp
- `TRANSACTIONS`: posted, pending, reversed, or failed money movement

The generator includes a small number of deliberate data quality cases for dbt tests and cleanup logic: duplicate transaction IDs, missing optional values, and invalid statuses. These are synthetic examples.
