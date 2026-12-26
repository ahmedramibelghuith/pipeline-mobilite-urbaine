# Lire les indicateurs du dashboard

[English](kpis.md) | **Français**

Les trajets couvrent novembre 2024 à janvier 2025. Pour chaque page, voici ce que mesurent
les indicateurs et les décisions qu'un exploitant de vélos en libre-service peut en tirer.

## Usage de la flotte

![Page Usage de la flotte](powerbi/usage.png)

| Indicateur | Valeur | Calcul |
|---|---|---|
| Trajets | 8 142 600 | trajets de 1 min à 24 h, sans doublons |
| Trajets par jour | 88 507 | trajets / jours observés |
| Part du vélo électrique | 69,2 % | trajets en vélo électrique / total |
| Durée moyenne | 10,9 min | minutes de trajet / trajets |

La moyenne par jour cache une forte baisse saisonnière : 123 603 trajets par jour en novembre,
68 516 en janvier. L'hiver laisse donc de la marge pour sortir des vélos de la rue et les réviser
avant le printemps.

Le tableau par heure sert à placer les équipes. En semaine, la demande monte à 8 h puis à 17 h.
Le mardi à 17 h, le réseau enregistre environ 9 500 trajets en une heure, contre 4 000 à 10 h.
Les vélos doivent être en place avant ces deux pics. Le week-end, la demande s'étale
sur l'après-midi et le rééquilibrage peut attendre la fin de matinée.

Plus de deux trajets sur trois se font en électrique. Une grande partie du service dépend donc
de la recharge des batteries.

## Impact météo

![Page Impact météo](powerbi/meteo.png)

| Indicateur | Valeur | Calcul |
|---|---|---|
| Effet de la pluie | -44 % | trajets sous la pluie / trajets attendus par temps sec |
| Effet de la neige | -30 % | même calcul, sur 56 heures de neige |
| Trajets par heure selon la température | 2 383 sous 0 °C, 8 196 à partir de 15 °C | trajets / heures observées |

Il pleut plus souvent à certaines heures et certains mois. Pour isoler l'effet de la pluie,
chaque heure est comparée aux heures sèches du même mois, à la même heure et au même type de jour
(semaine ou week-end). La baisse est de 40 % sous une pluie faible et de 52 % à partir de 1 mm par heure.

Une prévision de pluie permet ainsi de réduire les tournées de rééquilibrage du lendemain,
ou d'avancer une opération de maintenance. L'effet de la neige est moins sûr, car 56 heures
sur 2 208 font un petit échantillon.

Le graphique par température est une comparaison brute. Les heures les plus douces tombent
surtout en journée et en novembre, ce qui explique une partie de l'écart.

## Usure des équipements

![Page Usure](powerbi/usure.png)

| Indicateur | Valeur | Calcul |
|---|---|---|
| Disponibilité des stations | 93,7 % | moyenne des taux mensuels publiés, janvier 2024 à janvier 2025 |
| Réparations par mois | 26 782 | réparations de vélos, moyenne de janvier à novembre 2024 |
| Réparations pour 1 000 trajets | 7,0 | réparations / trajets, sur les mêmes mois |
| Flotte contrôlée par mois | 58,7 % | vélos distincts contrôlés ou réparés / flotte moyenne |
| Interventions par mois | 4 699 | déplacements de techniciens en station |
| Intensité d'utilisation | 4,7 à 19,2 min | minutes de trajet par borne et par jour, selon l'arrondissement |
| Vélos hors service | 11,7 % | vélos hors service / vélos en station, le 25 décembre 2026 |

Les cinq premiers indicateurs viennent des
[rapports d'exploitation mensuels](https://citibikenyc.com/system-data/operating-reports) de Citi Bike.

La maintenance n'a pas suivi la demande. Entre janvier et octobre 2024, les trajets sont passés
de 1,9 à 5,1 millions par mois, pendant que les réparations baissaient de 27 307 à 24 385.
Il y avait donc 14,5 réparations pour 1 000 trajets en janvier et 4,7 en octobre. La part de la flotte
contrôlée dans le mois est passée de 64,9 % en juin à 50,0 % en novembre. Un exploitant peut s'en servir
pour prévoir ses effectifs d'atelier avant l'été.

La disponibilité des stations a reculé de 95,3 % en février 2024 à 92,1 % en novembre, avant
de remonter à 93,5 % en janvier 2025. Sur 2 216 stations, ces trois points de moins équivalent
à environ 70 stations arrêtées en permanence. Les interventions sont restées stables,
entre 4 518 et 4 917 par mois. Les rapports ne donnent pas la cause des arrêts.

Les rapports de décembre 2024 et janvier 2025 indiquent exactement les mêmes réparations (21 302)
et les mêmes vélos contrôlés (18 159) que celui de novembre. Ces valeurs semblent recopiées
et ne sont pas utilisées.

Les rapports ne détaillent pas les arrondissements. Le dernier graphique utilise donc le flux
temps réel : dans le Bronx, un vélo en station sur quatre (25,7 %) ne pouvait pas être loué, contre
8,4 % à Manhattan, où les bornes servent pourtant quatre fois plus. L'usage intensif n'explique donc pas
cet écart à lui seul. Ce graphique repose sur 120 relevés d'une seule journée, deux ans après
les trajets. Il indique où vérifier en premier, sans suffire pour décider.

## Rentabilité

![Page Rentabilité](powerbi/rentabilite.png)

| Indicateur | Valeur | Calcul |
|---|---|---|
| Recette | 34,9 M$ | tarifs publics appliqués à chaque trajet + part d'abonnement |
| Coût | 36,7 M$ | usure par minute + exploitation par trajet |
| Taux de marge | -5,3 % | (recette - coût) / recette |
| Stations déficitaires | 54 % | stations dont la marge est négative / stations actives |

Ces montants sont des estimations, calées sur les comptes 2024 publiés par NYC DOT. Ils ne comptent
que l'argent des usagers. En 2024, le sponsoring a rapporté 12,7 M$ de plus, et c'est lui qui a rendu
le réseau bénéficiaire : sans cette somme, l'année 2024 aurait fini à -3,0 %.

Le filtre par type de vélo donne le résultat le plus utile. Un trajet électrique rapporte 5,19 $
pour un coût de 4,50 $. Un trajet classique rapporte 2,25 $ pour 4,54 $, parce que les 45 premières
minutes sont incluses pour les abonnés. L'écart réel est sans doute plus faible : le modèle applique
le même coût par minute aux deux types, alors qu'un vélo électrique demande aussi des batteries.

La carte fait ressortir les stations autour de Central Park. 7 Ave & Central Park South dégage
43 343 $ sur trois mois. Une panne y coûte plus cher qu'ailleurs, ce qui en fait
des stations à surveiller en premier.

Le Bronx est le seul arrondissement où la recette par trajet (5,66 $) dépasse le coût (4,67 $).
Ce résultat est à prendre avec prudence, car les abonnements à tarif réduit ne sont pas identifiables
dans les données et la recette y est peut-être surestimée.
