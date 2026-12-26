# Pipeline Data & BI – Mobilité urbaine

[English](README.md) | **Français**

Pipeline de données sur les vélos en libre-service de New York (Citi Bike) :
collecte, traitement Spark, entrepôt PostgreSQL et restitution Power BI / Excel.

![Page Usage de la flotte](docs/powerbi/usage.png)

| Impact météo | Usure | Rentabilité |
|---|---|---|
| ![Impact météo](docs/powerbi/meteo.png) | ![Usure](docs/powerbi/usure.png) | ![Rentabilité](docs/powerbi/rentabilite.png) |

[Ce que mesurent ces indicateurs et ce qu'ils permettent de décider](docs/kpis.fr.md)

Le rapport Power BI est dans [powerbi/](powerbi/). Une [version statique](docs/apercu.png) est aussi
générée en Python à partir des marts ([docs/apercu.py](docs/apercu.py)).

## Architecture

```
Citi Bike S3 (trajets mensuels) ──┐
Open-Meteo (météo horaire) ───────┼─> Airflow ─> Spark ─> Parquet ─> PostgreSQL ─> Power BI
NYC Open Data (quartiers) ────────┤                                             └> Excel VBA
Rapports Citi Bike (PDF) ─────────┤
GBFS (état des stations, 1 min) ──┘
```

Trois mois chargés par le DAG `citibike_mensuel` :

![DAG citibike_mensuel dans Airflow](docs/airflow.png)

## Sources

| Source | Contenu | Volume |
|---|---|---|
| [Citi Bike System Data](https://citibikenyc.com/system-data) | un trajet par ligne : heures, stations, GPS, type de vélo | 2 à 5 millions de trajets par mois |
| [Flux GBFS Citi Bike](https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json) | vélos et bornes disponibles ou hors service par station | environ 3,6 millions de lignes par jour (2 521 stations x 1 440 min) |
| [Rapports d'exploitation Citi Bike](https://citibikenyc.com/system-data/operating-reports) | réparations, vélos contrôlés, disponibilité des stations | un PDF par mois |
| [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) | température, pluie, neige, vent (CC BY 4.0) | horaire |
| [NTA 2020, NYC Open Data](https://data.cityofnewyork.us/resource/9nt8-h7nd) | contours des quartiers | 262 zones |
| [NYC DOT, comptes 2024](https://www.nyc.gov/html/dot/downloads/pdf/2024-report-bike-share-financial-data.pdf) | recettes et charges du réseau | annuel |

Pourquoi pas les autres :
- **Vélib'** publie l'état des stations, mais je n'ai pas trouvé d'historique des trajets.
- **Taxis NYC (TLC)** : gros volume, mais des zones à la place des coordonnées GPS, et rien sur l'état du matériel.

## Lancer le projet

Il faut Docker, environ 6 Go de RAM libre et 10 Go de disque.

```bash
cp .env.example .env          # puis changer les mots de passe
docker compose build
docker compose up -d
```

Airflow : http://localhost:8080 (utilisateur `admin`). PostgreSQL : `localhost:5433`, base `mobilite`.

Charger novembre 2024 à janvier 2025 :

```bash
docker compose exec airflow-scheduler \
  airflow dags backfill -s 2024-11-10 -e 2025-01-11 citibike_mensuel
```

Charger les rapports de maintenance de janvier 2024 à janvier 2025, puis reconstruire les marts :

```bash
docker compose exec airflow-scheduler \
  airflow dags backfill -s 2024-01-20 -e 2025-01-21 maintenance_mensuelle
docker compose exec airflow-scheduler python -m mobilite.marts
```

Les DAGs sont en pause au départ. Le lendemain du premier démarrage du collecteur, activer
l'agrégation quotidienne :

```bash
docker compose exec airflow-scheduler airflow dags unpause gbfs_quotidien
```

Activer `citibike_mensuel` lance aussitôt le dernier mois publié, puis un mois à chaque passage.

Tests :

```bash
docker compose run --rm --no-deps collecteur python -m pytest -q -p no:cacheprovider tests
```

## Fonctionnement

- `citibike_mensuel` (le 10 du mois) télécharge les trajets et la météo, nettoie avec Spark,
  charge une partition mensuelle puis reconstruit les marts. Relancer un mois le remplace.
- `maintenance_mensuelle` (le 20 du mois) lit le rapport d'exploitation en PDF et en extrait
  les chiffres de maintenance. Un champ introuvable arrête le chargement.
- `collecteur` relève l'état des stations chaque minute. Le flux n'a pas d'historique :
  les données commencent au démarrage du service.
- `gbfs_quotidien` agrège chaque nuit la journée précédente par station et par heure.

Sont écartés les trajets de moins d'une minute, de plus de 24 h, en double ou hors du mois.
Le chargement s'arrête si le nombre de trajets s'écarte de plus de 5 % du chiffre de NYC DOT :

| Mois | Trajets chargés | NYC DOT | Écart |
|---|---|---|---|
| nov. 2024 | 3 708 097 | 3 706 568 | +0,04 % |
| déc. 2024 | 2 310 503 | 2 309 751 | +0,03 % |

## Modèle

- `dwh` : `fact_trajets` (partitionnée par mois), `fact_etat_station`, `maintenance_mensuelle`, `dim_station`, `dim_date`, `meteo_horaire`
- `mart` : `usage_horaire`, `station_jour`, `flux_quartiers`, `etat_equipements`, `maintenance`

## Limites

- **Rentabilité = estimation.** La recette d'usage applique les tarifs publics
  (`config/tarifs.csv`) à chaque trajet. Les occasionnels sont tous comptés au trajet simple,
  car les données ne distinguent pas les pass journée. Les abonnements et les charges sont
  ensuite calés sur les comptes 2024 de NYC DOT, à partir des seuls trajets 2024 chargés.
  Le sponsoring (12,7 M$ en 2024) n'est pas compté.
- **Usure.** Les trajets ne contiennent pas d'identifiant de vélo. L'usure se lit
  dans les rapports mensuels de l'exploitant, pour l'ensemble du réseau, et dans les minutes
  d'utilisation par station. Les rapports de décembre 2024 et janvier 2025 répètent à l'unité près
  les réparations de novembre : `mart.maintenance` écarte ces valeurs.
  Seul le taux de vélos hors service par arrondissement vient du collecteur, le 25 décembre 2026.
- **Distance** à vol d'oiseau, donc inférieure à la distance parcourue.

## Prochaine étape

Laisser tourner le collecteur plusieurs semaines pour vérifier l'écart entre arrondissements,
qui repose pour l'instant sur 120 relevés du 25 décembre 2026.
