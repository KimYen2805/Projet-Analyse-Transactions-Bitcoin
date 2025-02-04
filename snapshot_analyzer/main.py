from pyspark.sql import SparkSession
from load_snapshot import *

# 🛠️ Initialisation de la session Spark pour le traitement des données distribuées
spark = SparkSession.builder.appName("SnapshotAnalyzer").getOrCreate()
print("✅ Connecté à Spark !")

# 📂 Définition du chemin contenant les fichiers .parquet
initial_path = "/media/romain/PHOTOS/SNAPSHOT/EDGES/hour/"

# 👀 Affichage des 10 premières lignes du DataFrame chargé
load_snapshot(spark, initial_path).show()
