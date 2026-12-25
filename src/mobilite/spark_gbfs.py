"""Agrège par heure les relevés de stations d'une journée."""
import argparse

from pyspark.sql import functions as F

from mobilite.config import FUSEAU, LAKE, RAW_GBFS, connexion, jdbc, session_spark

SCHEMA = """releve long, station_id string, num_bikes_available int, num_ebikes_available int,
num_bikes_disabled int, num_docks_available int, num_docks_disabled int,
is_installed int, is_renting int, last_reported long"""


def agreger(releves):
    vide = F.when(F.col("num_bikes_available") == 0, 1).otherwise(0)
    pleine = F.when(F.col("num_docks_available") == 0, 1).otherwise(0)
    local = F.from_utc_timestamp(F.timestamp_seconds("releve"), FUSEAU)
    return (
        releves.where("is_installed = 1")
        .dropDuplicates(["station_id", "releve"])
        .groupBy(F.date_trunc("hour", local).alias("heure"), F.col("station_id").alias("gbfs_id"))
        .agg(
            F.count("*").cast("short").alias("nb_releves"),
            F.avg("num_bikes_available").cast("float").alias("velos_dispo"),
            F.avg("num_ebikes_available").cast("float").alias("vae_dispo"),
            F.avg("num_bikes_disabled").cast("float").alias("velos_hs"),
            F.avg("num_docks_available").cast("float").alias("bornes_libres"),
            F.avg("num_docks_disabled").cast("float").alias("bornes_hs"),
            F.sum(vide).cast("short").alias("releves_vide"),
            F.sum(pleine).cast("short").alias("releves_pleine"),
        )
    )


def main(jour):
    source = RAW_GBFS / f"jour={jour}"
    if not source.exists():
        raise SystemExit(f"aucun relevé pour {jour}, le collecteur tournait-il ?")

    spark = session_spark(f"gbfs_{jour}")
    releves = spark.read.json(str(source), schema=SCHEMA)
    chemin = str(LAKE / "etat_stations" / f"jour={jour}")
    releves.coalesce(4).write.mode("overwrite").parquet(chemin)
    releves = spark.read.parquet(chemin)

    with connexion() as cx, cx.cursor() as cur:
        cur.execute("DELETE FROM dwh.fact_etat_station WHERE heure >= %s::date "
                    "AND heure < %s::date + 1", (jour, jour))
    url, options = jdbc()
    agreger(releves).coalesce(4).write.mode("append").jdbc(
        url, "dwh.fact_etat_station", properties=options)
    print(f"{jour} : {releves.count()} lignes brutes")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--jour", required=True, help="AAAA-MM-JJ")
    main(p.parse_args().jour)
