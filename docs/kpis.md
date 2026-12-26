# Lire les indicateurs du dashboard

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
| Vélos hors service | 11,7 % | vélos hors service / vélos en station |
| Bornes hors service | 0,6 % | bornes hors service / bornes de la station, occupées ou non |
| Temps station vide | 5,2 % | relevés sans aucun vélo disponible / relevés |
| Intensité d'utilisation | 4,7 à 19,2 min | minutes de trajet par borne et par jour, selon l'arrondissement |

Environ 4 700 vélos étaient en station sans pouvoir être loués. Dans le Bronx, c'est un vélo
sur quatre (25,7 %), contre 8,4 % à Manhattan. Les stations du Bronx sont aussi vides 10,5 % du temps,
contre 3,5 % à Manhattan : un habitant y trouve moins souvent un vélo en état de marche.

Le nuage de points montre que les quartiers les moins utilisés ont le plus de vélos hors service.
L'usage intensif n'explique donc pas ces écarts à lui seul. Des réparations moins fréquentes
ou du vandalisme sont possibles, mais ces données ne permettent pas de trancher. Pour l'exploitant,
la première vérification serait le délai d'intervention dans le Bronx.

Ces taux viennent de 99 relevés faits le 25 décembre 2026, sur moins de deux heures. L'utilisation,
elle, est calculée sur les trois mois de trajets. Il faut plusieurs semaines de relevés avant
de s'en servir pour décider.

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
