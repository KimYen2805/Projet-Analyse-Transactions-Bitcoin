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
- Cartes Thermiques: Analyse de l'intensité des transactions à travers le temps grâce à des heat maps ...
- Analyse de Réseau: Visualisation des connexions entre adresses Bitcoin ...

## Installation
1. Cloner le dépôt

```
git clone https://forge.univ-lyon1.fr/p2107434/salade3fruits.git
```
2. Installer les dépendances
3. Configurer le fichier .env avec les paramètres appropriés

## Source des Données
Les analyses sont basées sur le jeu de données disponible à: https://zenodo.org/records/12581515

## Équipe
- VALLETTE-GRISEL Romain
- LE Kim Yen
- KIEU Minh Dung







