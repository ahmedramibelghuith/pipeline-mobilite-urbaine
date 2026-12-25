from datetime import date, datetime

import pytest

from mobilite.config import CONFIG
from mobilite.spark_trajets import SCHEMA, nettoyer, tarifer


def trajet(id_, debut, fin, velo="classic_bike", usager="member", arrivee=(40.76, -73.98)):
    return (id_, velo, datetime.fromisoformat(debut), datetime.fromisoformat(fin),
            "A", "1.01", "B", "2.02", 40.75, -73.99, *arrivee, usager)


def nettoyes(spark, *lignes):
    df = spark.createDataFrame(list(lignes), SCHEMA)
    return nettoyer(df, date(2025, 1, 1), date(2025, 2, 1))


def test_rejets(spark):
    df = nettoyes(
        spark,
        trajet("ok", "2025-01-10 08:00:00", "2025-01-10 08:10:00"),
        trajet("ok", "2025-01-10 08:00:00", "2025-01-10 08:10:00"),
        trajet("court", "2025-01-10 08:00:00", "2025-01-10 08:00:20"),
        trajet("perdu", "2025-01-10 08:00:00", "2025-01-12 08:00:00"),
        trajet("inverse", "2025-01-10 08:00:00", "2025-01-10 07:00:00"),
        trajet("autre_mois", "2024-12-31 23:59:00", "2025-01-01 00:10:00"),
    )
    assert [r.ride_id for r in df.collect()] == ["ok"]


def test_distance(spark):
    lignes = {r.ride_id: r.distance_km for r in nettoyes(
        spark,
        trajet("ok", "2025-01-10 08:00:00", "2025-01-10 08:10:00"),
        trajet("sans_gps", "2025-01-10 08:00:00", "2025-01-10 08:10:00", arrivee=(0.0, 0.0)),
    ).collect()}
    assert lignes["ok"] == pytest.approx(1.395, abs=0.01)
    assert lignes["sans_gps"] is None


@pytest.mark.parametrize("jour, velo, usager, minutes, attendu", [
    ("2025-01-10", "classic_bike", "member", 45, 0.00),
    ("2025-01-10", "classic_bike", "member", 50, 1.25),
    ("2025-01-10", "electric_bike", "member", 10, 2.50),
    ("2025-01-05", "electric_bike", "member", 10, 2.40),   # avant la hausse du 6 janvier
    ("2025-01-10", "classic_bike", "casual", 30, 4.99),
    ("2025-01-10", "electric_bike", "casual", 10, 8.79),
])
def test_tarifs(spark, jour, velo, usager, minutes, attendu):
    tarifs = spark.read.csv(str(CONFIG / "tarifs.csv"), header=True,
                            schema="debut date, type_usager string, deblocage double, "
                                   "minutes_incluses int, prix_minute double")
    df = nettoyes(spark, trajet("t", f"{jour} 08:00:00", f"{jour} 08:{minutes:02d}:00", velo, usager))
    ligne, = tarifer(df, tarifs).collect()
    assert float(ligne.recette_usage) == pytest.approx(attendu)
