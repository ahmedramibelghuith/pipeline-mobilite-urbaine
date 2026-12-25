"""Agrège chaque nuit les relevés de stations de la veille (heure de New York)."""
from datetime import timedelta

import pendulum
from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="gbfs_quotidien",
    schedule="0 1 * * *",
    start_date=pendulum.datetime(2024, 11, 1, tz="America/New_York"),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=5)},
    tags=["mobilite"],
) as dag:
    BashOperator(
        task_id="agreger_releves",
        bash_command="python -m mobilite.spark_gbfs --jour "
                     "{{ data_interval_start.in_timezone('America/New_York').to_date_string() }}",
    )
