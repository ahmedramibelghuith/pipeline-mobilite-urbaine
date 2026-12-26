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
| [Usure](../docs/powerbi/usure.png) | réparations, disponibilité des stations, intensité d'utilisation, vélos hors service |
| [Rentabilité](../docs/powerbi/rentabilite.png) | recette, coût et marge estimés par arrondissement et par station |

## Modèle

Schéma en étoile. Faits : `Usage`, `StationJour`, `Equipements`, `Maintenance`.
Dimensions : `Date`, `Station`, `Meteo`, `TypeVelo`. Les mesures DAX sont dans la table `Mesures`,
et recopiées dans [mesures.dax](mesures.dax) pour les lire sans Power BI.

La page Usure couvre janvier 2024 à janvier 2025. Seuls les vélos hors service par arrondissement
viennent du collecteur ; la date des relevés est affichée sur le graphique.
