from datetime import datetime

from airflow import DAG
from airflow.providers.standard.operators.bash import BashOperator


with DAG(
    dag_id="banking_snowflake_pipeline",
    description="Load banking files to Snowflake, run dbt, then snapshot customers",
    start_date=datetime(2025, 1, 1),
    schedule=None,
    catchup=False,
    tags=["banking", "snowflake", "dbt"],
) as dag:

    load_raw_data = BashOperator(
        task_id="load_raw_data",
        bash_command="python /opt/airflow/ingestion/load_raw_data.py",
    )

    dbt_run = BashOperator(
        task_id="dbt_run",
        bash_command=(
            "cd /opt/airflow/dbt/banking_analytics && "
            "/home/airflow/dbt-venv/bin/dbt run "
            "--profiles-dir /opt/airflow/dbt/banking_analytics"
        ),
    )

    dbt_snapshot = BashOperator(
        task_id="dbt_snapshot",
        bash_command=(
            "cd /opt/airflow/dbt/banking_analytics && "
            "/home/airflow/dbt-venv/bin/dbt snapshot "
            "--profiles-dir /opt/airflow/dbt/banking_analytics"
        ),
    )

    load_raw_data >> dbt_run >> dbt_snapshot