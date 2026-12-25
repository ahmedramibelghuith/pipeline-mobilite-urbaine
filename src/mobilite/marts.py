"""Calibre les coûts unitaires, reconstruit les marts et contrôle le résultat."""
import csv

from mobilite.config import CONFIG, SQL, connexion

# Trajets mensuels publiés par NYC DOT, pour vérifier les chargements.
OFFICIEL = {"202411": 3_706_568, "202412": 2_309_751}


def calibrer(c, trajets, membres, minutes, recette_usage):
    """Ramène les comptes 2024 à des montants unitaires.

    L'abonnement par trajet est ce qui manque à la recette d'usage estimée
    pour retrouver la recette moyenne publiée.
    """
    usure = (c["pieces_2024"] + c["amortissement_2024"]) / c["trajets_2024"]
    total = c["charges_totales_2024"] / c["trajets_2024"]
    recette = c["recette_usagers_2024"] / c["trajets_2024"]
    return {
        "usure_par_minute": usure / (minutes / trajets),
        "exploitation_par_trajet": total - usure,
        "abonnement_par_trajet_membre": max(0, recette - recette_usage / trajets) * trajets / membres,
    }


def main():
    with open(CONFIG / "couts.csv", encoding="utf-8") as f:
        comptes = {r["cle"]: float(r["valeur"]) for r in csv.DictReader(f)}

    with connexion() as cx, cx.cursor() as cur:
        # calibrage sur 2024 seulement, l'année des comptes
        cur.execute("""SELECT count(*), count(*) FILTER (WHERE type_usager = 'member'),
                              sum(duree_min)::float8, sum(recette_usage)::float8
                       FROM dwh.fact_trajets WHERE debut < '2025-01-01'""")
        stats = cur.fetchone()
        if not stats[0]:
            raise SystemExit("aucun trajet 2024 chargé, calibrage impossible")
        for cle, valeur in calibrer(comptes, *stats).items():
            cur.execute("""INSERT INTO dwh.parametres_couts VALUES (%s, %s, %s)
                           ON CONFLICT (cle) DO UPDATE SET valeur = excluded.valeur""",
                        (cle, valeur, "calculé à partir de config/couts.csv"))
            print(f"{cle} = {valeur:.4f}")

    with connexion() as cx:
        cx.autocommit = True
        with cx.cursor() as cur:
            cur.execute((SQL / "02_marts.sql").read_text(encoding="utf-8"))
            controler(cur)


def controler(cur):
    cur.execute("""SELECT to_char(debut, 'YYYYMM'), count(*) FROM dwh.fact_trajets
                   GROUP BY 1 ORDER BY 1""")
    for mois, n in cur.fetchall():
        ref = OFFICIEL.get(mois)
        print(f"{mois} : {n} trajets" + (f", {n / ref - 1:+.2%} / NYC DOT" if ref else ""))
        if ref and abs(n / ref - 1) > 0.05:
            raise SystemExit(f"{mois} : plus de 5 % d'écart avec le chiffre officiel")

    cur.execute("""SELECT (SELECT count(*) FROM dwh.fact_trajets),
                          (SELECT sum(trajets) FROM mart.usage_horaire)""")
    faits, mart = cur.fetchone()
    if faits != mart:
        raise SystemExit(f"mart incohérent : {faits} trajets contre {mart}")


if __name__ == "__main__":
    main()
