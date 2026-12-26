"""Charge les chiffres de maintenance des rapports d'exploitation Citi Bike (PDF mensuels)."""
import argparse
import io
import re
import urllib.request

from mobilite.config import connexion

URL = ("https://mot-marketing-whitelabel-prod.s3.amazonaws.com/nyc/"
       "{nom}-{annee}-Citi-Bike-Monthly-Report.pdf")
MOIS = ("January February March April May June July August September "
        "October November December").split()

NOMBRE = r"([\d,]+(?:\.\d+)?)"
CHAMPS = {
    "trajets": rf"There were {NOMBRE} trips in",
    "flotte_moyenne": rf"average bike fleet last month was {NOMBRE}",
    "stations": rf"There were {NOMBRE} active stations at the end",
    "reparations": rf"bike shop at Gowanus completed {NOMBRE} bicycle repairs",
    "velos_controles": rf"{NOMBRE} total unique bikes were checked or repaired",
    "interventions": rf"Technicians made a total of {NOMBRE} station visits",
    "disponibilite": rf"Station uptime for the month was {NOMBRE}\s?%",
}


def adresse(mois):
    return URL.format(nom=MOIS[int(mois[4:]) - 1], annee=mois[:4])


def lire(texte):
    """Extrait les chiffres du texte ; un champ absent arrête le chargement."""
    texte = re.sub(r"\s+", " ", texte)
    valeurs = {}
    for champ, motif in CHAMPS.items():
        trouve = re.search(motif, texte)
        if not trouve:
            raise ValueError(f"champ introuvable dans le rapport : {champ}")
        valeurs[champ] = float(trouve.group(1).replace(",", ""))
    valeurs["disponibilite"] = round(valeurs["disponibilite"] / 100, 6)
    return valeurs


def texte_pdf(contenu):
    from pypdf import PdfReader

    return " ".join(page.extract_text() for page in PdfReader(io.BytesIO(contenu)).pages)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mois", required=True, help="AAAAMM")
    mois = parser.parse_args().mois

    url = adresse(mois)
    with urllib.request.urlopen(url, timeout=120) as reponse:
        valeurs = lire(texte_pdf(reponse.read()))

    ligne = {"mois": f"{mois[:4]}-{mois[4:]}-01", **valeurs, "source": url}
    with connexion() as cx, cx.cursor() as cur:
        cur.execute("DELETE FROM dwh.maintenance_mensuelle WHERE mois = %(mois)s", ligne)
        cur.execute("""INSERT INTO dwh.maintenance_mensuelle
                         (mois, trajets, flotte_moyenne, stations, reparations,
                          velos_controles, interventions, disponibilite, source)
                       VALUES (%(mois)s, %(trajets)s, %(flotte_moyenne)s, %(stations)s,
                               %(reparations)s, %(velos_controles)s, %(interventions)s,
                               %(disponibilite)s, %(source)s)""", ligne)
    print(ligne)


if __name__ == "__main__":
    main()
