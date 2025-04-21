# Projet Bitcoin - Salade3Fruits

## Présentation du Projet
Ce projet visait à analyser les transactions Bitcoin à partir d'un jeu de données réel afin d'en extraire des informations pertinentes. Nous avons développé un site web interactif permettant de visualiser la distribution des transactions par secteur, leur évolution temporelle via des cartes thermiques, et les connexions entre adresses à travers un graphe de réseau.

## Structure du Projet
- data_files/: Données Bitcoin et fichiers traités
- local_treatment/: Scripts de traitement des données
- rapports/: Rapports d'analyse rédigés par les membres de l'équipe
- web_dashboard/: Code source du tableau de bord web interactif
- .env: Fichier contenant les variables d'environnement pour la configuration
- .gitignore: Fichier pour spécifier les fichiers et dossiers à exclure du contrôle de version

## Liste des fonctionnalités
- Analyse Sectorielle: Visualisation horaire des transactions Bitcoin par graphiques secteurs. Le diagramme circulaire illustre la distribution des transactions sur 24 heures, chaque segment représentant une heure distincte avec son volume transactionnel affiché numériquement et différencié par couleur, permettant d'identifier rapidement les périodes de forte et faible activité.

- Cartes Thermiques:  Analyse mensuelle de l'intensité des transactions grâce à des heat maps. Ces visualisations montrent les variations de volume des transactions Bitcoin au cours des mois, utilisant des gradients de couleurs pour distinguer les périodes d'activité élevée (couleurs chaudes) et faible (couleurs froides). Idéal pour identifier les tendances saisonnières et les cycles mensuels d'utilisation.

- Analyse de Réseau:  Visualisation des connexions entre adresses Bitcoin à travers des graphes interactifs. Cette analyse permet de cartographier les relations entre les wallets, de visualiser les flux de transactions et d'identifier les nœuds importants du réseau. Les données sont stockées dans des formats optimisés (Parquet) pour une analyse efficace et incluent l'intégration avec WalletExplorer pour une identification enrichie des entités.
## Installation
1. Cloner le dépôt

```
git clone https://forge.univ-lyon1.fr/p2107434/salade3fruits.git
```
2. Installer les dépendances
```
cd salade3fruits
pip install -r requirements.txt
```
3. Configurer le fichier .env avec les paramètres appropriés
4. Lancer les scripts d'analyse
```
python3 local_treatment/secteurs/graphPie_html.py
```

```
python3 local_treatment/secteurs/graphPie_html.py
```

```
python3  local_treatment/Heatmaps/aggreated_node_table.py
python3  local_treatment/Heatmaps/aggregated_nodetable.py
python3  local_treatment/Heatmaps/by_month.py
python3  local_treatment/Heatmaps/by_year.py
python3  local_treatment/Heatmaps/heatmap_general_final.py
```

```
python3  local_treatment/network/graph_network.py
```

```
python3  local_treatment/network/treatment_network.py
```

## Source des Données
Les analyses sont basées sur le jeu de données disponible à: https://zenodo.org/records/12581515

## Équipe
- VALLETTE-GRISEL Romain
- LE Kim Yen
- KIEU Minh Dung







