import os
from pathlib import Path

BASE = Path(os.environ.get("MOBILITE_BASE", "/opt/airflow"))
DATA = BASE / "data"
RAW_TRAJETS = DATA / "raw" / "trips"
RAW_GBFS = DATA / "raw" / "gbfs"
LAKE = DATA / "lake"
SQL = BASE / "sql"
CONFIG = BASE / "config_projet"

FUSEAU = "America/New_York"
JAR_POSTGRES = "/opt/jars/postgresql.jar"


def connexion():
    import psycopg2

    return psycopg2.connect(
        host=os.environ["PG_HOST"],
        dbname=os.environ["PG_DB"],
        user=os.environ["PG_USER"],
        password=os.environ["PG_PASSWORD"],
    )


def jdbc():
    url = f"jdbc:postgresql://{os.environ['PG_HOST']}:5432/{os.environ['PG_DB']}"
    options = {
        "user": os.environ["PG_USER"],
        "password": os.environ["PG_PASSWORD"],
        "driver": "org.postgresql.Driver",
        "reWriteBatchedInserts": "true",
        "batchsize": "10000",
    }
    return url, options


def session_spark(nom):
    from pyspark.sql import SparkSession

    # Les heures sont manipulées telles quelles (heure locale de New York).
    # Tout est forcé en UTC pour que Spark et le JDBC ne les décalent pas.
    return (
        SparkSession.builder.appName(nom)
        .master(os.environ.get("SPARK_MASTER", "local[8]"))
        .config("spark.driver.memory", os.environ.get("SPARK_MEMOIRE", "4g"))
        .config("spark.driver.extraJavaOptions", "-Duser.timezone=UTC")
        .config("spark.sql.session.timeZone", "UTC")
        .config("spark.sql.shuffle.partitions", "16")
        .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
        .config("spark.ui.enabled", "false")
        .config("spark.jars", JAR_POSTGRES)
        .getOrCreate()
    )
