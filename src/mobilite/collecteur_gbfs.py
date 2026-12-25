"""Relève l'état de toutes les stations chaque minute.

Environ 2 500 stations x 1 440 minutes = 3,6 millions de lignes par jour.
Un fichier par relevé, rangé par jour (heure de New York).
"""
import gzip
import json
import logging
import time
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

from mobilite.config import FUSEAU, RAW_GBFS

URL = "https://gbfs.lyft.com/gbfs/2.3/bkn/en/station_status.json"
CHAMPS = (
    "station_id", "num_bikes_available", "num_ebikes_available", "num_bikes_disabled",
    "num_docks_available", "num_docks_disabled", "is_installed", "is_renting",
    "last_reported",
)
# Le flux change toutes les 60 s, mais le cache sert parfois l'ancienne version :
# à un appel par minute, un relevé sur trois était perdu.
PERIODE = 20

log = logging.getLogger("collecteur")


def aplatir(flux):
    releve = flux["last_updated"]
    return [{"releve": releve, **{c: s.get(c) for c in CHAMPS}}
            for s in flux["data"]["stations"]]


def ecrire(lignes, racine=RAW_GBFS):
    releve = lignes[0]["releve"]
    jour = datetime.fromtimestamp(releve, ZoneInfo(FUSEAU)).date()
    dossier = racine / f"jour={jour}"
    dossier.mkdir(parents=True, exist_ok=True)
    cible = dossier / f"{releve}.json.gz"
    # le point initial fait ignorer le fichier par Spark tant qu'il n'est pas complet
    partiel = dossier / f".{releve}.part"
    with gzip.open(partiel, "wt") as f:
        f.writelines(json.dumps(ligne) + "\n" for ligne in lignes)
    partiel.rename(cible)
    return cible


def boucle():
    dernier = None
    while True:
        try:
            with urllib.request.urlopen(URL, timeout=20) as rep:
                lignes = aplatir(json.load(rep))
            if lignes[0]["releve"] != dernier:
                log.info("%s : %d stations", ecrire(lignes).name, len(lignes))
                dernier = lignes[0]["releve"]
        except Exception:
            log.exception("relevé manqué")
        time.sleep(PERIODE - time.time() % PERIODE)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    boucle()
