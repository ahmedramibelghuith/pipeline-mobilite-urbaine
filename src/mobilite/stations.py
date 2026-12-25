"""Dimension station : rattache chaque station à son quartier."""
import json

from psycopg2.extras import execute_values
from shapely import STRtree
from shapely.geometry import Point, shape

from mobilite.config import DATA, connexion

HORS_NYC = ("New Jersey", "Jersey City / Hoboken")


class Quartiers:
    def __init__(self, geojson):
        self.zones = [
            (shape(f["geometry"]), f["properties"]["boroname"], f["properties"]["ntaname"])
            for f in geojson["features"]
        ]
        self.index = STRtree([z[0] for z in self.zones])

    def trouver(self, lat, lng):
        p = Point(lng, lat)
        i = self.index.query(p, predicate="within")
        if len(i):
            return self.zones[i[0]][1:]
        if lng < -74.02:
            return HORS_NYC
        # stations sur un quai ou un pont : on prend le quartier le plus proche
        return self.zones[self.index.nearest(p)][1:]


def charger(stations):
    """stations : liste de (station_id, nom, lat, lng) issue des trajets."""
    quartiers = Quartiers(json.loads((DATA / "raw" / "quartiers.geojson").read_text()))
    flux = json.loads((DATA / "raw" / "stations.json").read_text())["data"]["stations"]

    fusion = {sid: [sid, None, nom, lat, lng, None] for sid, nom, lat, lng in stations}
    for s in flux:
        sid = s.get("short_name") or s["station_id"]
        if sid in fusion:
            fusion[sid][1], fusion[sid][5] = s["station_id"], s.get("capacity")
        else:
            fusion[sid] = [sid, s["station_id"], s["name"], s["lat"], s["lon"], s.get("capacity")]

    lignes = [(*v, *quartiers.trouver(v[3], v[4])) for v in fusion.values()]
    with connexion() as cx, cx.cursor() as cur:
        execute_values(cur, """
            INSERT INTO dwh.dim_station
              (station_id, gbfs_id, nom, lat, lng, capacite, arrondissement, quartier)
            VALUES %s
            ON CONFLICT (station_id) DO UPDATE SET
              gbfs_id = excluded.gbfs_id, nom = excluded.nom, lat = excluded.lat,
              lng = excluded.lng, capacite = excluded.capacite,
              arrondissement = excluded.arrondissement, quartier = excluded.quartier
        """, lignes)
    return len(lignes)
