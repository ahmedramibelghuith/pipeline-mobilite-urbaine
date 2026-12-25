"""Charge un mois de trajets Citi Bike.

Citi Bike publie le mois M au début de M+1 : le DAG passe le 10.
Rattrapage : airflow dags backfill -s 2024-11-10 -e 2025-01-11 citibike_mensuel
"""
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.bash import BashOperator

MOIS = "{{ data_interval_start.strftime('%Y%m') }}"

with DAG(
    dag_id="citibike_mensuel",
    schedule="0 6 10 * *",
    start_date=datetime(2024, 11, 10),
    catchup=False,
    max_active_runs=1,
    default_args={"retries": 2, "retry_delay": timedelta(minutes=10)},
    tags=["mobilite"],
) as dag:
    trajets = BashOperator(
        task_id="telecharger_trajets",
        bash_command=f"python -m mobilite.extraction trajets --mois {MOIS}",
        # la publication a parfois quelques jours de retard
        retries=5,
        retry_delay=timedelta(hours=12),
    )
    meteo = BashOperator(
        task_id="charger_meteo",
        bash_command=f"python -m mobilite.extraction meteo --mois {MOIS}",
    )
    referentiels = BashOperator(
        task_id="telecharger_referentiels",
        bash_command="python -m mobilite.extraction referentiels",
    )
    spark = BashOperator(
        task_id="spark_trajets",
        bash_command=f"python -m mobilite.spark_trajets --mois {MOIS}",
    )
    marts = BashOperator(
        task_id="construire_marts",
        bash_command="python -m mobilite.marts",
    )

    [trajets, referentiels] >> spark
    [spark, meteo] >> marts
