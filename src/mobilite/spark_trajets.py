"""Nettoie un mois de trajets et le charge dans PostgreSQL."""
import argparse
from datetime import date

from pyspark.sql import Window
from pyspark.sql import functions as F

from mobilite import stations
from mobilite.config import CONFIG, LAKE, RAW_TRAJETS, connexion, jdbc, session_spark

SCHEMA = """ride_id string, rideable_type string, started_at timestamp, ended_at timestamp,
start_station_name string, start_station_id string, end_station_name string,
end_station_id string, start_lat double, start_lng double, end_lat double, end_lng double,
member_casual string"""

DUREE_MIN = 1        # en dessous : vélo raccroché aussitôt
DUREE_MAX = 24 * 60  # au-delà : vélo considéré comme perdu par l'exploitant


def distance_km(lat1, lng1, lat2, lng2):
    """Haversine, en colonnes Spark."""
    a = (F.pow(F.sin(F.radians(lat2 - lat1) / 2), 2)
         + F.cos(F.radians(lat1)) * F.cos(F.radians(lat2))
         * F.pow(F.sin(F.radians(lng2 - lng1) / 2), 2))
    return 2 * 6371 * F.asin(F.sqrt(a))


def nettoyer(brut, debut, fin):
    duree = (F.col("ended_at").cast("double") - F.col("started_at").cast("double")) / 60
    # une arrivée sans GPS est parfois notée (0, 0)
    gps_ok = (F.col("start_lat").between(40, 41.5) & F.col("end_lat").between(40, 41.5)
              & F.col("start_lng").between(-75, -73) & F.col("end_lng").between(-75, -73))
    return (
        brut
        .withColumn("duree_min", duree)
        .where(F.col("duree_min").between(DUREE_MIN, DUREE_MAX))
        .where((F.col("started_at") >= F.lit(debut)) & (F.col("started_at") < F.lit(fin)))
        .dropDuplicates(["ride_id"])
        .withColumn("distance_km", F.when(gps_ok, distance_km(
            F.col("start_lat"), F.col("start_lng"), F.col("end_lat"), F.col("end_lng"))))
        .withColumn("type_velo", F.when(F.col("rideable_type") == "electric_bike", "electrique")
                    .otherwise("classique"))
    )


def tarifer(trajets, tarifs):
    """Recette d'usage estimée : déblocage + minutes facturées.

    Un VAE est facturé dès la première minute, un vélo classique seulement
    au-delà des minutes incluses.
    """
    suivant = Window.partitionBy("type_usager").orderBy("debut")
    grille = tarifs.withColumn("fin", F.lead("debut").over(suivant))
    jour = F.to_date("started_at")
    valide = ((F.col("member_casual") == F.col("type_usager")) & (jour >= F.col("debut"))
              & (F.col("fin").isNull() | (jour < F.col("fin"))))
    minutes = F.ceil("duree_min")
    facturees = (F.when(F.col("type_velo") == "electrique", minutes)
                 .otherwise(F.greatest(minutes - F.col("minutes_incluses"), F.lit(0))))
    return (
        trajets.join(F.broadcast(grille), valide)
        .withColumn("recette_usage",
                    (F.col("deblocage") + facturees * F.col("prix_minute")).cast("decimal(8,2)"))
        .drop(*tarifs.columns, "fin")
    )


def stations_du_mois(trajets):
    def cote(c):
        return trajets.select(F.col(f"{c}_station_id").alias("id"),
                              F.col(f"{c}_station_name").alias("nom"),
                              F.col(f"{c}_lat").alias("lat"), F.col(f"{c}_lng").alias("lng"))
    lignes = (
        cote("start").unionByName(cote("end"))
        .where("id is not null and lat between 40 and 41.5 and lng between -75 and -73")
        .groupBy("id")
        .agg(F.mode("nom").alias("nom"), F.avg("lat").alias("lat"), F.avg("lng").alias("lng"))
        .collect()
    )
    return [tuple(r) for r in lignes]


def preparer_partition(mois, debut, fin):
    table = f"dwh.fact_trajets_{mois}"
    with connexion() as cx, cx.cursor() as cur:
        cur.execute(f"""CREATE TABLE IF NOT EXISTS {table} PARTITION OF dwh.fact_trajets
                        FOR VALUES FROM ('{debut}') TO ('{fin}')""")
        cur.execute(f"TRUNCATE {table}")
    return table


def main(mois):
    annee, m = int(mois[:4]), int(mois[4:])
    debut = date(annee, m, 1)
    fin = date(annee + m // 12, m % 12 + 1, 1)

    spark = session_spark(f"trajets_{mois}")
    brut = spark.read.csv(str(RAW_TRAJETS / "csv" / mois), schema=SCHEMA, header=True,
                          enforceSchema=False)
    tarifs = spark.read.csv(
        str(CONFIG / "tarifs.csv"), header=True,
        schema="debut date, type_usager string, deblocage double, "
               "minutes_incluses int, prix_minute double")

    propre = tarifer(nettoyer(brut, debut, fin), tarifs)
    chemin = str(LAKE / "trajets" / f"mois={mois}")
    propre.write.mode("overwrite").parquet(chemin)
    propre = spark.read.parquet(chemin)

    nb_stations = stations.charger(stations_du_mois(propre))

    table = preparer_partition(mois, debut, fin)
    url, options = jdbc()
    (propre.select(
        F.col("ride_id").alias("trajet_id"),
        F.col("started_at").alias("debut"), F.col("ended_at").alias("fin"),
        F.col("start_station_id").alias("station_depart"),
        F.col("end_station_id").alias("station_arrivee"),
        "type_velo", F.col("member_casual").alias("type_usager"),
        F.col("duree_min").cast("float"), F.col("distance_km").cast("float"),
        "recette_usage")
     .repartition(6)
     .write.mode("append").jdbc(url, table, properties=options))

    lus, gardes = brut.count(), propre.count()
    with connexion() as cx, cx.cursor() as cur:
        cur.execute(f"SELECT count(*) FROM {table}")
        charges = cur.fetchone()[0]
    print(f"{mois} : {lus} lus, {gardes} gardés ({gardes / lus:.1%}), "
          f"{charges} chargés, {nb_stations} stations")
    if charges != gardes:
        raise SystemExit("écart entre Parquet et PostgreSQL")
    if gardes < 0.9 * lus:
        raise SystemExit("plus de 10 % de lignes rejetées, vérifier le fichier source")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--mois", required=True, help="AAAAMM")
    main(p.parse_args().mois)
