# Dashboard Power BI

Ouvrir `MobiliteUrbaine.pbip` avec Power BI Desktop, puis cliquer sur **Actualiser**.
Les conteneurs Docker doivent tourner. À la première connexion, choisir l'onglet
**Base de données** et saisir l'utilisateur et le mot de passe PostgreSQL du fichier `.env`.
Si Power BI signale que la connexion n'est pas chiffrée, accepter : la base est locale.

Le serveur et la base se changent dans Transformer les données > Gérer les paramètres
(`Serveur`, `Base`).

## Pages

| Page | Contenu |
|---|---|
| [Usage de la flotte](../docs/powerbi/usage.png) | trajets par jour, rythme de la semaine, carte des stations |
| [Impact météo](../docs/powerbi/meteo.png) | effet de la pluie, de la neige et de la température |
| [Usure](../docs/powerbi/usure.png) | vélos et bornes hors service, intensité d'utilisation par quartier |
| [Rentabilité](../docs/powerbi/rentabilite.png) | recette, coût et marge estimés par arrondissement et par station |

## Modèle

Schéma en étoile. Faits : `Usage`, `StationJour`, `Equipements`.
Dimensions : `Date`, `Station`, `Meteo`, `TypeVelo`. Les mesures DAX sont dans la table `Mesures`,
et recopiées dans [mesures.dax](mesures.dax) pour les lire sans Power BI.

La page Usure ne couvre que la période où le collecteur a tourné ; elle est affichée sur la page.
