"""Charge le rapport d'exploitation mensuel de Citi Bike (maintenance des vélos et stations).

Rattrapage : airflow dags backfill -s 2024-01-20 -e 2025-01-21 maintenance_mensuelle
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

with DAG(
    dag_id="maintenance_mensuelle",
    schedule="0 6 20 * *",
    start_date=datetime(2024, 1, 20),
    catchup=False,
    max_active_runs=4,
    # le rapport paraît parfois avec plusieurs semaines de retard
    default_args={"retries": 5, "retry_delay": timedelta(days=2)},
    tags=["mobilite"],
) as dag:
    BashOperator(
        task_id="charger_rapport",
        bash_command="python -m mobilite.maintenance --mois {{ data_interval_start.strftime('%Y%m') }}",
    )
