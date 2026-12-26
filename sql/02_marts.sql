-- Tables lues par Power BI et Excel. Reconstruites en entier à chaque chargement.
BEGIN;

DROP TABLE IF EXISTS mart.usage_horaire, mart.station_jour, mart.flux_quartiers;

CREATE TABLE mart.usage_horaire AS
SELECT date_trunc('hour', debut)      AS heure,
       debut::date                    AS jour,
       extract(hour FROM debut)::int  AS heure_du_jour,
       type_velo,
       type_usager,
       count(*)::int                  AS trajets,
       sum(duree_min)::float8         AS minutes,
       sum(distance_km)::float8       AS km,
       sum(recette_usage)             AS recette_usage
FROM dwh.fact_trajets
GROUP BY 1, 2, 3, 4, 5;

-- Coûts : les pièces et l'amortissement suivent le temps d'utilisation,
-- les autres charges sont réparties au trajet (voir dwh.parametres_couts).
CREATE TABLE mart.station_jour AS
WITH p AS (
    SELECT max(valeur) FILTER (WHERE cle = 'usure_par_minute')       AS usure,
           max(valeur) FILTER (WHERE cle = 'exploitation_par_trajet') AS exploitation,
           max(valeur) FILTER (WHERE cle = 'abonnement_par_trajet_membre') AS abonnement
    FROM dwh.parametres_couts
),
departs AS (
    SELECT debut::date AS jour, station_depart AS station_id, type_velo,
           count(*)::int AS departs,
           count(*) FILTER (WHERE type_usager = 'member')::int AS departs_membres,
           sum(duree_min)::float8 AS minutes,
           sum(distance_km)::float8 AS km,
           sum(recette_usage)::float8 AS recette_usage
    FROM dwh.fact_trajets
    WHERE station_depart IS NOT NULL
    GROUP BY 1, 2, 3
),
arrivees AS (
    -- rattachées au jour de départ, pour rester dans le même mois
    SELECT debut::date AS jour, station_arrivee AS station_id, type_velo,
           count(*)::int AS arrivees
    FROM dwh.fact_trajets
    WHERE station_arrivee IS NOT NULL
    GROUP BY 1, 2, 3
)
SELECT jour, station_id, type_velo,
       coalesce(departs, 0)          AS departs,
       coalesce(arrivees, 0)         AS arrivees,
       coalesce(minutes, 0)          AS minutes,
       coalesce(km, 0)               AS km,
       coalesce(recette_usage, 0)    AS recette_usage,
       coalesce(departs_membres, 0) * p.abonnement AS recette_abonnement,
       coalesce(minutes, 0) * p.usure              AS cout_usure,
       coalesce(departs, 0) * p.exploitation       AS cout_exploitation
FROM departs FULL JOIN arrivees USING (jour, station_id, type_velo)
CROSS JOIN p;

CREATE TABLE mart.flux_quartiers AS
SELECT date_trunc('month', t.debut)::date AS mois,
       d.arrondissement AS arrondissement_depart, d.quartier AS quartier_depart,
       a.arrondissement AS arrondissement_arrivee, a.quartier AS quartier_arrivee,
       count(*)::int AS trajets,
       avg(t.duree_min)::float8 AS duree_moyenne
FROM dwh.fact_trajets t
JOIN dwh.dim_station d ON d.station_id = t.station_depart
JOIN dwh.dim_station a ON a.station_id = t.station_arrivee
GROUP BY 1, 2, 3, 4, 5;

CREATE OR REPLACE VIEW mart.etat_equipements AS
SELECT e.heure, e.heure::date AS jour, s.station_id,
       e.nb_releves, e.velos_dispo, e.vae_dispo, e.velos_hs,
       e.bornes_libres, e.bornes_hs, e.releves_vide, e.releves_pleine
FROM dwh.fact_etat_station e
JOIN dwh.dim_station s ON s.gbfs_id = e.gbfs_id;

-- Certains rapports répètent les réparations et les vélos contrôlés du mois précédent
-- à l'unité près. Ces valeurs recopiées sont écartées.
CREATE OR REPLACE VIEW mart.maintenance AS
WITH r AS (
    SELECT m.*,
           p.mois IS NOT NULL AS recopie
    FROM dwh.maintenance_mensuelle m
    LEFT JOIN dwh.maintenance_mensuelle p
           ON p.mois = m.mois - interval '1 month'
          AND p.reparations = m.reparations
          AND p.velos_controles = m.velos_controles
)
SELECT mois,
       (ARRAY['janv.','févr.','mars','avr.','mai','juin','juil.','août','sept.',
              'oct.','nov.','déc.'])[extract(month FROM mois)::int]
         || to_char(mois, ' YY')                       AS libelle,
       trajets, flotte_moyenne, stations, interventions, disponibilite,
       CASE WHEN NOT recopie THEN reparations END      AS reparations,
       CASE WHEN NOT recopie THEN velos_controles END  AS velos_controles
FROM r;

CREATE INDEX ON mart.station_jour (jour);
COMMIT;
