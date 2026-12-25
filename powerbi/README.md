# Dashboard Power BI

1. Power BI Desktop > Obtenir les données > Requête vide, une requête par bloc de `requetes.pq`.
2. Créer les relations (un à plusieurs, filtre simple) :

| Côté 1 | Côté plusieurs |
|---|---|
| `Date[jour]` | `Usage[jour]`, `StationJour[jour]`, `Equipements[jour]` |
| `Meteo[heure]` | `Usage[heure]` |
| `Station[station_id]` | `StationJour[station_id]`, `Equipements[station_id]` |

3. Marquer `Date` comme table de dates (colonne `jour`). Trier `nom_jour` par `jour_semaine`
   et `nom_mois` par `mois`.
4. Coller les mesures de `mesures.dax`.

## Pages

| Page | Visuels |
|---|---|
| Usage de la flotte | cartes `Trajets`, `Trajets par jour`, `Part électrique` ; courbe `Trajets` et `Trajets moyenne 7 j` par jour ; matrice jour x heure ; carte des stations |
| Impact météo | barres `Impact météo` par `Meteo[temps]` ; colonnes `Trajets par heure` par `tranche_temperature`, segment sur `type_velo` |
| Usure | `Taux vélos hors service` par quartier ; `Temps station vide` et `Temps station pleine` par heure ; nuage `Minutes par borne` x `Taux vélos hors service` |
| Rentabilité | cartes `Recette`, `Coût total`, `Taux de marge` ; `Marge` par arrondissement ; carte des stations colorée selon `Marge par trajet` ; `Stations déficitaires` |

La page Usure ne couvre que la période où le collecteur a tourné.
