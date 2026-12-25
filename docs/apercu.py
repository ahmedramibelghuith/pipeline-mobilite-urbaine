"""Dessine docs/apercu.png à partir des marts PostgreSQL.

pip install matplotlib psycopg2-binary
python docs/apercu.py
"""
from pathlib import Path

import matplotlib
import psycopg2

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, LogNorm
from matplotlib.ticker import FuncFormatter

RACINE = Path(__file__).resolve().parent.parent
BLEU, ORANGE, PALE = "#257de0", "#f47230", "#b6d5f8"
ENCRE, GRIS, GRILLE, AXE = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
RAMPE = LinearSegmentedColormap.from_list("bleus", ["#b6d5f8", "#6aabf1", "#257de0", "#1757ac", "#0e3d7e"])
MOIS = {11: "nov.", 12: "déc.", 1: "janv."}

plt.rcParams.update({
    "font.family": ["Segoe UI", "DejaVu Sans"], "font.size": 11,
    "text.color": ENCRE, "axes.edgecolor": AXE, "axes.labelcolor": GRIS,
    "xtick.color": GRIS, "ytick.color": GRIS, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRILLE,
    "grid.linewidth": 0.8, "axes.axisbelow": True,
    "xtick.major.size": 0, "ytick.major.size": 0,
})


def nombre(v, decimales=0):
    return f"{v:,.{decimales}f}".replace(",", " ").replace(".", ",")


def titre(ax, texte, detail):
    ax.set_title(texte, loc="left", fontsize=13, fontweight="semibold", pad=26)
    ax.annotate(detail, (0, 1), xycoords="axes fraction", xytext=(0, 20), textcoords="offset points",
                color=GRIS, fontsize=10, va="top")


def lire(sql):
    env = dict(l.split("=", 1) for l in (RACINE / ".env").read_text().splitlines()
               if "=" in l and not l.startswith("#"))
    with psycopg2.connect(host="localhost", port=5433, dbname=env["POSTGRES_DB"],
                          user=env["POSTGRES_USER"], password=env["POSTGRES_PASSWORD"]) as cx:
        with cx.cursor() as cur:
            cur.execute(sql)
            return cur.fetchall()


def cartes(fig):
    (total, jours, electrique, duree), = lire("""
        SELECT sum(trajets), count(DISTINCT jour),
               sum(trajets) FILTER (WHERE type_velo = 'electrique')::float / sum(trajets),
               sum(minutes) / sum(trajets) FROM mart.usage_horaire""")
    valeurs = [("Trajets analysés", nombre(total / 1e6, 2) + " M"),
               ("Trajets par jour", nombre(total / jours)),
               ("Part du vélo électrique", nombre(100 * electrique) + " %"),
               ("Durée moyenne", nombre(duree, 1) + " min")]
    for i, (nom, valeur) in enumerate(valeurs):
        x = 0.05 + i * 0.235
        fig.text(x, 0.922, nom, color=GRIS, fontsize=11)
        fig.text(x, 0.892, valeur, fontsize=26, fontweight="semibold")


def par_jour(ax):
    r = lire("""SELECT jour, sum(trajets),
                       avg(sum(trajets)) OVER (ORDER BY jour ROWS 6 PRECEDING)::float,
                       row_number() OVER (ORDER BY jour)
                FROM mart.usage_horaire GROUP BY jour ORDER BY jour""")
    ax.plot([x[0] for x in r], [x[1] for x in r], color=PALE, lw=1.5, label="par jour")
    ax.plot([x[0] for x in r if x[3] >= 7], [x[2] for x in r if x[3] >= 7],
            color=BLEU, lw=2.2, label="moyenne sur 7 jours")
    ax.set_ylim(0)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v / 1000:.0f} k" if v else "0"))
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(
        lambda v, _: f"1er {MOIS.get(mdates.num2date(v).month, '')} {mdates.num2date(v).year}"
        if mdates.num2date(v).month in MOIS else ""))
    ax.legend(frameon=False, loc="upper right", ncols=2, labelcolor=GRIS)
    titre(ax, "Usage de la flotte", "Trajets par jour")


def par_heure(ax):
    for weekend, couleur, nom in ((False, BLEU, "semaine"), (True, ORANGE, "week-end")):
        r = lire(f"""SELECT heure_du_jour, sum(trajets)::float / count(DISTINCT jour)
                     FROM mart.usage_horaire JOIN dwh.dim_date USING (jour)
                     WHERE est_weekend = {weekend} GROUP BY 1 ORDER BY 1""")
        ax.plot([x[0] for x in r], [x[1] for x in r], color=couleur, lw=2.2, label=nom)
    ax.set_ylim(0)
    ax.set_xticks(range(0, 24, 4), [f"{h} h" for h in range(0, 24, 4)])
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: nombre(v)))
    ax.legend(frameon=False, loc="upper left", labelcolor=GRIS)
    titre(ax, "Rythme de la journée", "Trajets par heure, en moyenne")


def meteo(ax):
    # chaque heure de pluie ou de neige est comparée aux heures sèches
    # du même mois, à la même heure et au même type de jour
    r = dict(lire("""
        WITH h AS (
            SELECT heure, heure_du_jour, est_weekend, d.annee_mois,
                   CASE WHEN neige_cm > 0 THEN 'Neige' WHEN pluie_mm >= 1 THEN 'Pluie forte'
                        WHEN pluie_mm > 0 THEN 'Pluie faible' ELSE 'Sec' END AS temps,
                   sum(trajets) AS n
            FROM mart.usage_horaire JOIN dwh.meteo_horaire USING (heure) JOIN dwh.dim_date d USING (jour)
            GROUP BY 1, 2, 3, 4, 5),
        sec AS (SELECT annee_mois, heure_du_jour, est_weekend, avg(n) AS ref
                FROM h WHERE temps = 'Sec' GROUP BY 1, 2, 3)
        SELECT temps, (100 * (sum(n) / sum(ref) - 1))::float
        FROM h JOIN sec USING (annee_mois, heure_du_jour, est_weekend)
        WHERE temps <> 'Sec' GROUP BY 1"""))
    noms = ["Pluie faible", "Pluie forte", "Neige"]
    ax.barh(noms, [r[n] for n in noms], color=BLEU, height=0.42)
    for i, n in enumerate(noms):
        ax.text(r[n] - 1, i, f"−{abs(r[n]):.0f} %", va="center", ha="right", fontweight="semibold")
    ax.set_xlim(min(r.values()) * 1.25, 0)
    ax.set_ylim(2.5, -0.75)   # laisse la place à la deuxième ligne du sous-titre
    ax.yaxis.tick_right()
    ax.grid(False)
    ax.set_xticks([])
    ax.spines["bottom"].set_visible(False)
    ax.spines["right"].set_visible(True)
    titre(ax, "Impact de la météo", "Trajets par rapport au temps sec, à mois, heure et type de jour égaux\nPluie forte : 1 mm par heure et plus")


def carte(fig, ax):
    r = lire("""SELECT lng, lat, sum(departs)::float / (SELECT count(DISTINCT jour) FROM mart.usage_horaire) AS d
                FROM mart.station_jour JOIN dwh.dim_station USING (station_id)
                WHERE arrondissement <> 'New Jersey' GROUP BY station_id, lng, lat
                HAVING sum(departs) > 0 ORDER BY d""")
    pts = ax.scatter([x[0] for x in r], [x[1] for x in r], c=[max(x[2], 1) for x in r], s=9,
                     cmap=RAMPE, norm=LogNorm(1, 300), linewidths=0)
    ax.set_aspect(1 / 0.758, adjustable="datalim")   # 1 / cos(latitude de New York)
    ax.axis("off")
    for nom, x, y in (("Manhattan", -74.009, 40.79), ("Bronx", -73.857, 40.865),
                      ("Queens", -73.866, 40.795), ("Brooklyn", -73.875, 40.655)):
        ax.text(x, y, nom, color=GRIS, fontsize=10, ha="center")
    barre = fig.colorbar(pts, ax=ax, orientation="horizontal", fraction=0.035, pad=0.02, shrink=0.6, anchor=(0, 1))
    barre.set_ticks([1, 10, 100, 300], labels=["1", "10", "100", "300"])
    barre.outline.set_visible(False)
    titre(ax, "Carte des stations", f"Départs par jour, {nombre(len(r))} stations")


def rentabilite(ax):
    r = lire("""SELECT arrondissement,
                       sum(recette_usage + recette_abonnement) / sum(departs),
                       sum(cout_usure + cout_exploitation) / sum(departs)
                FROM mart.station_jour JOIN dwh.dim_station USING (station_id)
                WHERE arrondissement <> 'New Jersey'
                GROUP BY 1 HAVING sum(departs) > 0 ORDER BY sum(departs) DESC""")
    for i, (_, recette, cout) in enumerate(r):
        for decalage, v, couleur in ((-0.17, recette, BLEU), (0.17, cout, ORANGE)):
            ax.bar(i + decalage, v, width=0.31, color=couleur,
                   label=("recette", "coût")[decalage > 0] if i == 0 else None)
            ax.text(i + decalage, v + 0.08, nombre(v, 2), ha="center", fontsize=9.5)
    ax.set_xticks(range(len(r)), [x[0] for x in r])
    ax.set_yticks([])
    ax.set_ylim(0, 7)
    ax.legend(frameon=False, loc="upper left", ncols=2, labelcolor=GRIS)
    titre(ax, "Rentabilité estimée", "Dollars par trajet, selon l'arrondissement de départ")


def barres(ax, r, unite=""):
    noms = [x[0] for x in r]
    ax.barh(noms, [x[1] for x in r], color=BLEU, height=0.42)
    for i, x in enumerate(r):
        ax.text(x[1] + max(v[1] for v in r) * 0.02, i, nombre(x[1], 1) + unite,
                va="center", fontweight="semibold")
    ax.invert_yaxis()
    ax.grid(False)
    ax.set_xticks([])
    ax.set_xlim(0, max(x[1] for x in r) * 1.18)
    ax.spines["bottom"].set_visible(False)
    ax.spines["left"].set_visible(True)


def hors_service(ax):
    (debut, fin, releves), = lire("""
        SELECT min(jour), max(jour), sum(n)::int
        FROM (SELECT jour, heure, max(nb_releves) AS n FROM mart.etat_equipements GROUP BY 1, 2) h""")
    r = lire("""SELECT arrondissement,
                       (100 * sum(velos_hs * nb_releves)
                        / sum((velos_hs + velos_dispo) * nb_releves))::float
                FROM mart.etat_equipements JOIN dwh.dim_station USING (station_id)
                WHERE arrondissement <> 'New Jersey' GROUP BY 1 ORDER BY 2 DESC""")
    barres(ax, r, " %")
    periode = f"le {debut:%d/%m/%Y}" if debut == fin else f"du {debut:%d/%m/%Y} au {fin:%d/%m/%Y}"
    titre(ax, "Usure : vélos hors service",
          f"Part des vélos en station, {nombre(releves)} relevés {periode}")


def intensite(ax):
    r = lire("""
        WITH s AS (SELECT station_id, sum(minutes) AS minutes FROM mart.station_jour GROUP BY 1)
        SELECT arrondissement, sum(minutes) / sum(capacite)
                               / (SELECT count(DISTINCT jour) FROM mart.usage_horaire)
        FROM s JOIN dwh.dim_station USING (station_id)
        WHERE arrondissement <> 'New Jersey' AND capacite > 0 GROUP BY 1 ORDER BY 2 DESC""")
    barres(ax, r)
    titre(ax, "Usure : intensité d'utilisation", "Minutes de trajet par borne et par jour, nov. 2024 à janv. 2025")


fig = plt.figure(figsize=(16, 16), dpi=120, facecolor="white")
fig.text(0.05, 0.968, "Mobilité urbaine : vélos en libre-service à New York",
         fontsize=21, fontweight="semibold")
fig.text(0.05, 0.951, "Citi Bike, novembre 2024 à janvier 2025", color=GRIS, fontsize=12)
cartes(fig)
grille = fig.add_gridspec(3, 6, left=0.05, right=0.97, top=0.825, bottom=0.05,
                          hspace=0.42, wspace=0.75)
par_jour(fig.add_subplot(grille[0, :4]))
par_heure(fig.add_subplot(grille[0, 4:]))
carte(fig, fig.add_subplot(grille[1:, :2]))
meteo(fig.add_subplot(grille[1, 2:4]))
rentabilite(fig.add_subplot(grille[1, 4:]))
hors_service(fig.add_subplot(grille[2, 2:4]))
intensite(fig.add_subplot(grille[2, 4:]))
fig.text(0.05, 0.018, "Sources : Citi Bike System Data, flux GBFS Citi Bike, Open-Meteo. Recettes et coûts estimés "
         "à partir des tarifs publics et des comptes 2024 publiés par NYC DOT.", color=GRIS, fontsize=9.5)
fig.savefig(RACINE / "docs" / "apercu.png", metadata={"Software": None})
