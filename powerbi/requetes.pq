// Power Query : créer une requête vide par bloc, avec le nom indiqué.
// Paramètres à créer : Serveur = "localhost:5433", Base = "mobilite"

// Date
let Source = PostgreSQL.Database(Serveur, Base), T = Source{[Schema="dwh", Item="dim_date"]}[Data] in T

// Station
let Source = PostgreSQL.Database(Serveur, Base), T = Source{[Schema="dwh", Item="dim_station"]}[Data] in T

// Meteo
let
    Source = PostgreSQL.Database(Serveur, Base),
    T = Source{[Schema="dwh", Item="meteo_horaire"]}[Data],
    Tranche = Table.AddColumn(T, "tranche_temperature", each
        if [temperature_c] = null then "inconnue"
        else if [temperature_c] < 0 then "1. moins de 0 °C"
        else if [temperature_c] < 5 then "2. 0 à 5 °C"
        else if [temperature_c] < 10 then "3. 5 à 10 °C"
        else if [temperature_c] < 15 then "4. 10 à 15 °C"
        else "5. 15 °C et plus", type text),
    Temps = Table.AddColumn(Tranche, "temps", each
        if [neige_cm] > 0 then "Neige" else if [pluie_mm] > 0 then "Pluie" else "Sec", type text)
in
    Temps

// Usage
let Source = PostgreSQL.Database(Serveur, Base), T = Source{[Schema="mart", Item="usage_horaire"]}[Data] in T

// StationJour
let Source = PostgreSQL.Database(Serveur, Base), T = Source{[Schema="mart", Item="station_jour"]}[Data] in T

// Equipements
let Source = PostgreSQL.Database(Serveur, Base), T = Source{[Schema="mart", Item="etat_equipements"]}[Data] in T

// Flux
let Source = PostgreSQL.Database(Serveur, Base), T = Source{[Schema="mart", Item="flux_quartiers"]}[Data] in T
