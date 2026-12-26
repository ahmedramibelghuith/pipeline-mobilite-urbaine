CREATE SCHEMA IF NOT EXISTS dwh;
CREATE SCHEMA IF NOT EXISTS mart;

CREATE TABLE IF NOT EXISTS dwh.dim_date (
    jour          date PRIMARY KEY,
    annee         smallint NOT NULL,
    mois          smallint NOT NULL,
    nom_mois      text NOT NULL,
    annee_mois    integer NOT NULL,
    jour_semaine  smallint NOT NULL,   -- 1 = lundi
    nom_jour      text NOT NULL,
    est_weekend   boolean NOT NULL
);

INSERT INTO dwh.dim_date
SELECT d::date,
       extract(year FROM d), extract(month FROM d),
       (ARRAY['janvier','février','mars','avril','mai','juin','juillet',
              'août','septembre','octobre','novembre','décembre'])[extract(month FROM d)::int],
       to_char(d, 'YYYYMM')::int,
       extract(isodow FROM d),
       (ARRAY['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche'])[extract(isodow FROM d)::int],
       extract(isodow FROM d) >= 6
FROM generate_series('2024-01-01'::date, '2027-12-31'::date, interval '1 day') d
ON CONFLICT DO NOTHING;

CREATE TABLE IF NOT EXISTS dwh.dim_station (
    station_id   text PRIMARY KEY,     -- identifiant court, ex. 6560.01
    gbfs_id      text,                 -- identifiant du flux temps réel
    nom          text NOT NULL,
    lat          double precision NOT NULL,
    lng          double precision NOT NULL,
    capacite     integer,
    arrondissement text NOT NULL,
    quartier     text NOT NULL
);

CREATE TABLE IF NOT EXISTS dwh.meteo_horaire (
    heure          timestamp PRIMARY KEY,   -- heure locale de New York
    temperature_c  real,
    pluie_mm       real,
    neige_cm       real,
    vent_kmh       real
);

-- une partition par mois, créée par le job Spark
CREATE TABLE IF NOT EXISTS dwh.fact_trajets (
    trajet_id       text NOT NULL,
    debut           timestamp NOT NULL,
    fin             timestamp NOT NULL,
    station_depart  text,
    station_arrivee text,
    type_velo       text NOT NULL,
    type_usager     text NOT NULL,
    duree_min       real NOT NULL,
    distance_km     real,                    -- vol d'oiseau
    recette_usage   numeric(8,2) NOT NULL
) PARTITION BY RANGE (debut);

CREATE TABLE IF NOT EXISTS dwh.fact_etat_station (
    heure              timestamp NOT NULL,
    gbfs_id            text NOT NULL,
    nb_releves         smallint NOT NULL,
    velos_dispo        real NOT NULL,
    vae_dispo          real NOT NULL,
    velos_hs           real NOT NULL,
    bornes_libres      real NOT NULL,
    bornes_hs          real NOT NULL,
    releves_vide       smallint NOT NULL,
    releves_pleine     smallint NOT NULL,
    PRIMARY KEY (heure, gbfs_id)
);

CREATE TABLE IF NOT EXISTS dwh.parametres_couts (
    cle     text PRIMARY KEY,
    valeur  double precision NOT NULL,
    source  text NOT NULL
);

-- chiffres des rapports d'exploitation, tels que publiés
CREATE TABLE IF NOT EXISTS dwh.maintenance_mensuelle (
    mois             date PRIMARY KEY,
    trajets          integer NOT NULL,
    flotte_moyenne   integer NOT NULL,
    stations         integer NOT NULL,
    reparations      integer NOT NULL,
    velos_controles  integer NOT NULL,          -- vélos distincts
    interventions    integer NOT NULL,          -- déplacements en station
    disponibilite    double precision NOT NULL, -- "station uptime", entre 0 et 1
    source           text NOT NULL
);
