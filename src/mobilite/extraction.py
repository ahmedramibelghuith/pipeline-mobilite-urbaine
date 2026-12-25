"""Récupération des sources : trajets Citi Bike, météo, quartiers, stations."""
import argparse
import calendar
import json
import shutil
import urllib.parse
import urllib.request
import zipfile

from mobilite.config import DATA, FUSEAU, RAW_TRAJETS, connexion

URL_TRAJETS = "https://s3.amazonaws.com/tripdata/{mois}-citibike-tripdata.zip"
URL_METEO = "https://archive-api.open-meteo.com/v1/archive"
URL_QUARTIERS = "https://data.cityofnewyork.us/resource/9nt8-h7nd.geojson?$limit=500"
URL_STATIONS = "https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_information.json"


def telecharger(url, cible):
    cible.parent.mkdir(parents=True, exist_ok=True)
    partiel = cible.with_name(cible.name + ".part")
    with urllib.request.urlopen(url, timeout=60) as rep, open(partiel, "wb") as f:
        shutil.copyfileobj(rep, f, 1024 * 1024)
    partiel.rename(cible)
    return cible


def trajets(mois):
    archive = RAW_TRAJETS / f"{mois}-citibike-tripdata.zip"
    if not archive.exists():
        telecharger(URL_TRAJETS.format(mois=mois), archive)

    dossier = RAW_TRAJETS / "csv" / mois
    shutil.rmtree(dossier, ignore_errors=True)
    dossier.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            nom = info.filename.rsplit("/", 1)[-1]
            # les archives contiennent aussi des fichiers __MACOSX/._xxx.csv
            if not nom.endswith(".csv") or nom.startswith("._"):
                continue
            with z.open(info) as src, open(dossier / nom, "wb") as dst:
                shutil.copyfileobj(src, dst, 1024 * 1024)
    print(f"{mois} : {len(list(dossier.glob('*.csv')))} fichiers extraits")


def meteo(mois):
    annee, m = int(mois[:4]), int(mois[4:])
    params = urllib.parse.urlencode({
        "latitude": 40.75,
        "longitude": -73.98,
        "start_date": f"{annee}-{m:02d}-01",
        "end_date": f"{annee}-{m:02d}-{calendar.monthrange(annee, m)[1]}",
        "hourly": "temperature_2m,precipitation,snowfall,wind_speed_10m",
        "timezone": FUSEAU,
    })
    with urllib.request.urlopen(f"{URL_METEO}?{params}", timeout=60) as rep:
        h = json.load(rep)["hourly"]
    lignes = list(zip(h["time"], h["temperature_2m"], h["precipitation"],
                      h["snowfall"], h["wind_speed_10m"]))
    with connexion() as cx, cx.cursor() as cur:
        cur.executemany(
            """INSERT INTO dwh.meteo_horaire VALUES (%s, %s, %s, %s, %s)
               ON CONFLICT (heure) DO UPDATE SET
                 temperature_c = excluded.temperature_c, pluie_mm = excluded.pluie_mm,
                 neige_cm = excluded.neige_cm, vent_kmh = excluded.vent_kmh""",
            lignes,
        )
    print(f"{mois} : {len(lignes)} heures de météo")


def referentiels():
    telecharger(URL_QUARTIERS, DATA / "raw" / "quartiers.geojson")
    telecharger(URL_STATIONS, DATA / "raw" / "stations.json")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("source", choices=["trajets", "meteo", "referentiels"])
    p.add_argument("--mois", help="AAAAMM")
    a = p.parse_args()
    if a.source == "referentiels":
        referentiels()
    else:
        {"trajets": trajets, "meteo": meteo}[a.source](a.mois)
