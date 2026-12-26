import pytest

from mobilite.maintenance import adresse, lire

# extraits du rapport de novembre 2024
TEXTE = """There were 2,216 active stations at the end of the month. The average bike fleet last month was
36,328.0 with 37,337 bikes in the fleet on the last day of the month.
There were 3,697,104 trips in November, with an average 123,237.0 trips per day.
There were 2,216 active Citi Bike stations at the end of November. Technicians made a total of 4,690
station visits to address dock and station field maintenance orders. Station uptime for the month was 92.1344%.
The bike shop at Gowanus completed 21,302 bicycle repairs in November. 18,159 total unique bikes
were checked or repaired during the month in depots or in the field."""


def test_lecture_du_rapport():
    v = lire(TEXTE)
    assert v.pop("disponibilite") == pytest.approx(0.921344)
    assert v == {"trajets": 3697104, "flotte_moyenne": 36328, "stations": 2216,
                 "reparations": 21302, "velos_controles": 18159, "interventions": 4690}


def test_champ_absent():
    with pytest.raises(ValueError, match="reparations"):
        lire(TEXTE.replace("Gowanus", "Brooklyn"))


def test_adresse():
    assert adresse("202501").endswith("/January-2025-Citi-Bike-Monthly-Report.pdf")
