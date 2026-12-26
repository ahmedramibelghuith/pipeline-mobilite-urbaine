# Data Pipeline & BI: Urban Mobility

**English** | [Français](README.fr.md)

Data pipeline for New York's bike share system (Citi Bike): ingestion, Spark processing,
a PostgreSQL warehouse, and reporting in Power BI and Excel.

![Fleet usage page](docs/powerbi/usage.png)

| Weather impact | Equipment wear | Profitability |
|---|---|---|
| ![Weather impact](docs/powerbi/meteo.png) | ![Equipment wear](docs/powerbi/usure.png) | ![Profitability](docs/powerbi/rentabilite.png) |

The dashboard is in French. [What the KPIs measure and which decisions they support](docs/kpis.md) (in French)

The Power BI report is in [powerbi/](powerbi/). A [static version](docs/apercu.png) is also
generated in Python from the marts ([docs/apercu.py](docs/apercu.py)).

## Architecture

```
Citi Bike S3 (monthly trips) ─────┐
Open-Meteo (hourly weather) ──────┼─> Airflow ─> Spark ─> Parquet ─> PostgreSQL ─> Power BI
NYC Open Data (neighborhoods) ────┤                                             └> Excel VBA
Citi Bike reports (PDF) ──────────┤
GBFS (station status, 1 min) ─────┘
```

Three months loaded by the `citibike_mensuel` DAG:

![citibike_mensuel DAG in Airflow](docs/airflow.png)

## Data sources

| Source | Content | Volume |
|---|---|---|
| [Citi Bike System Data](https://citibikenyc.com/system-data) | one row per trip: times, stations, GPS, bike type | 2 to 5 million trips per month |
| [Citi Bike GBFS feed](https://gbfs.citibikenyc.com/gbfs/2.3/gbfs.json) | available and out-of-service bikes and docks per station | about 3.6 million rows per day (2,521 stations x 1,440 min) |
| [Citi Bike operating reports](https://citibikenyc.com/system-data/operating-reports) | repairs, bikes checked, station uptime | one PDF per month |
| [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) | temperature, rain, snow, wind (CC BY 4.0) | hourly |
| [NTA 2020, NYC Open Data](https://data.cityofnewyork.us/resource/9nt8-h7nd) | neighborhood boundaries | 262 areas |
| [NYC DOT, 2024 accounts](https://www.nyc.gov/html/dot/downloads/pdf/2024-report-bike-share-financial-data.pdf) | system revenue and expenses | yearly |

Why not the others:
- **Vélib'** (Paris) publishes station status, but I found no trip history.
- **NYC taxis (TLC)**: high volume, but zones instead of GPS coordinates, and nothing on equipment condition.

## Running the project

You need Docker, about 6 GB of free RAM and 10 GB of disk space.

```bash
cp .env.example .env          # then change the passwords
docker compose build
docker compose up -d
```

Airflow: http://localhost:8080 (user `admin`). PostgreSQL: `localhost:5433`, database `mobilite`.

Load November 2024 to January 2025:

```bash
docker compose exec airflow-scheduler \
  airflow dags backfill -s 2024-11-10 -e 2025-01-11 citibike_mensuel
```

Load the maintenance reports from January 2024 to January 2025, then rebuild the marts:

```bash
docker compose exec airflow-scheduler \
  airflow dags backfill -s 2024-01-20 -e 2025-01-21 maintenance_mensuelle
docker compose exec airflow-scheduler python -m mobilite.marts
```

DAGs are paused at first. The day after the collector first starts, enable the daily aggregation:

```bash
docker compose exec airflow-scheduler airflow dags unpause gbfs_quotidien
```

Enabling `citibike_mensuel` immediately loads the latest published month, then one month per run.

Tests:

```bash
docker compose run --rm --no-deps collecteur python -m pytest -q -p no:cacheprovider tests
```

## How it works

- `citibike_mensuel` (on the 10th of each month) downloads trips and weather, cleans them with Spark,
  loads a monthly partition, then rebuilds the marts. Rerunning a month replaces it.
- `maintenance_mensuelle` (on the 20th of each month) reads the operating report PDF and extracts
  the maintenance figures. A missing field stops the load.
- `collecteur` records station status every minute. The feed has no history, so the data starts
  when the service does.
- `gbfs_quotidien` aggregates the previous day by station and hour every night.

Trips shorter than one minute, longer than 24 hours, duplicated or outside the month are dropped.
The load stops if the trip count differs from the NYC DOT figure by more than 5%:

| Month | Trips loaded | NYC DOT | Difference |
|---|---|---|---|
| Nov. 2024 | 3,708,097 | 3,706,568 | +0.04% |
| Dec. 2024 | 2,310,503 | 2,309,751 | +0.03% |

## Data model

- `dwh`: `fact_trajets` (partitioned by month), `fact_etat_station`, `maintenance_mensuelle`, `dim_station`, `dim_date`, `meteo_horaire`
- `mart`: `usage_horaire`, `station_jour`, `flux_quartiers`, `etat_equipements`, `maintenance`

## Limitations

- **Profitability is an estimate.** Usage revenue applies the public prices
  (`config/tarifs.csv`) to each trip. Casual riders are all counted as single rides,
  because the data does not identify day passes. Memberships and expenses are then
  calibrated on NYC DOT's 2024 accounts, using only the 2024 trips loaded.
  Sponsorship ($12.7M in 2024) is not included.
- **Wear.** Trips have no bike ID. Wear is read from the operator's monthly reports,
  for the whole system, and from minutes of use per station. The December 2024 and
  January 2025 reports repeat November's repair count exactly, so `mart.maintenance`
  leaves those values out. Only the share of out-of-service bikes by borough comes from
  the collector, on December 25, 2026.
- **Distance** is measured in a straight line, so it is shorter than the distance ridden.

## Next step

Keep the collector running for several weeks to check the gap between boroughs,
which currently rests on 120 snapshots from December 25, 2026.
