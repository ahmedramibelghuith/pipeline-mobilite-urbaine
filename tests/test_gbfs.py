import gzip
import json
from datetime import datetime

from mobilite.collecteur_gbfs import aplatir, ecrire
from mobilite.marts import calibrer
from mobilite.spark_gbfs import SCHEMA, agreger
from mobilite.stations import HORS_NYC, Quartiers


def test_fichier_range_au_jour_de_new_york(tmp_path):
    # 2 janvier 2025 à 03:00 UTC = 1er janvier à 22:00 à New York
    flux = {"last_updated": 1735786800, "data": {"stations": [
        {"station_id": "s1", "num_bikes_available": 3, "champ_inutile": 1}]}}
    fichier = ecrire(aplatir(flux), tmp_path)
    assert fichier.parent.name == "jour=2025-01-01"
    ligne = json.loads(gzip.open(fichier, "rt").read())
    assert ligne["num_bikes_available"] == 3 and "champ_inutile" not in ligne


def test_agregation_horaire(spark):
    t = 1735786800
    lignes = [
        (t, "s1", 0, 0, 2, 10, 0, 1, 1, t),
        (t, "s1", 0, 0, 2, 10, 0, 1, 1, t),       # relevé en double
        (t + 60, "s1", 4, 2, 0, 0, 1, 1, 1, t),
        (t, "s2", 5, 0, 0, 5, 0, 0, 0, t),        # station non installée
    ]
    r, = agreger(spark.createDataFrame(lignes, SCHEMA)).collect()
    assert r.heure == datetime(2025, 1, 1, 22)
    assert (r.nb_releves, r.velos_dispo, r.velos_hs) == (2, 2.0, 1.0)
    assert (r.releves_vide, r.releves_pleine) == (1, 1)


def test_quartiers():
    carre = {"type": "Polygon", "coordinates": [[[-74, 40.7], [-73.9, 40.7], [-73.9, 40.8],
                                                 [-74, 40.8], [-74, 40.7]]]}
    q = Quartiers({"features": [{"geometry": carre, "properties": {
        "boroname": "Manhattan", "ntaname": "Midtown"}}]})
    assert q.trouver(40.75, -73.95) == ("Manhattan", "Midtown")
    assert q.trouver(40.81, -73.95) == ("Manhattan", "Midtown")
    assert q.trouver(40.72, -74.05) == HORS_NYC


def test_calibrage_retombe_sur_les_comptes():
    comptes = {"trajets_2024": 100, "recette_usagers_2024": 400, "pieces_2024": 40,
               "amortissement_2024": 60, "charges_totales_2024": 420}
    p = calibrer(comptes, trajets=10, membres=8, minutes=120, recette_usage=20)
    assert p["usure_par_minute"] * 120 + p["exploitation_par_trajet"] * 10 == 42
    assert p["abonnement_par_trajet_membre"] * 8 + 20 == 40
