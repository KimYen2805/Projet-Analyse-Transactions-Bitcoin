from pyspark.sql import SparkSession
from pyspark.sql.functions import input_file_name, regexp_extract, to_timestamp
import os
import shutil


def create_spark_session(app_name: str, executor_memory: int = 16, driver_memory: int = 16):
    """
    Crée une session Spark avec les paramètres spécifiés.

    :param app_name: Nom de l'application Spark.
    :param executor_memory: Quantité de mémoire allouée aux exécuteurs (en Go).
    :param driver_memory: Quantité de mémoire allouée au driver (en Go).
    :return: Une instance de SparkSession.
    """
    spark = SparkSession.builder.appName(app_name) \
        .config("spark.executor.memory", f"{executor_memory}g") \
        .config("spark.driver.memory", f"{driver_memory}g") \
        .getOrCreate()

    print("✅ Connecté à Spark !")

    return spark


def save_to_parquet(df, filename: str):
    """
    Sauvegarde un DataFrame Spark en un unique fichier Parquet.

    :param df: DataFrame Spark à sauvegarder.
    :param filename: Nom du fichier de sortie (sans l'extension).
    """
    tmp_dir = f"{filename}_tmp"

    # 📝 Écriture du DataFrame en un seul fichier parquet
    df.coalesce(1).write.mode("overwrite").option("compression", "snappy").parquet(tmp_dir)

    # 📂 Récupérer le fichier généré
    parquet_files = [f for f in os.listdir(tmp_dir) if f.endswith(".parquet")]

    if parquet_files:
        # 📌 Renommer proprement le fichier
        os.rename(f"{tmp_dir}/{parquet_files[0]}", f"{filename}.snappy.parquet")

    # 🗑️ Supprimer le dossier temporaire
    shutil.rmtree(tmp_dir)

    print(f"✅ Fichier sauvegardé : {filename}.snappy.parquet")


def load_snapshot(spark: SparkSession, source_path: str):
    """
    Charge les fichiers Parquet à partir du répertoire spécifié, extrait la période (heure, jour, mois, année)
    à partir du nom du fichier, puis convertit les informations de date dans un format TIMESTAMP.

    Args:
        spark (SparkSession): La session Spark utilisée pour charger et traiter les données.
        source_path (str): Le chemin du répertoire contenant les fichiers Parquet, avec une structure
                           où la période est définie après '/EDGES/' (ex. "hour", "day", "month", "year").

    Returns:
        DataFrame: Un DataFrame Spark contenant les données chargées et transformées avec une colonne TIMESTAMP
                   correspondant à la date extraite du nom du fichier.

    Notes:
        - Si la période dans `source_path` est "ALL", tous les fichiers sont chargés sans modification de la date.
        - Le nom du fichier source est utilisé pour extraire la date et l'heure selon la période spécifiée dans le chemin.
        - Les formats de date extraits sont :
            - "hour" : yyyy-MM-dd-HH (année, mois, jour, heure)
            - "day" : yyyy-MM-dd (année, mois, jour)
            - "month" : yyyy-MM (année, mois)
            - "year" : yyyy (année)
        - Les colonnes temporaires `source_file` et `datetime` sont supprimées avant de retourner le DataFrame.
    """

    # Récupérer la période de la snapshot à partir du nom du chemin
    snapshot_period = source_path.split("/EDGES/", 1)[-1].rstrip("/")

    # 📥 Chargement de tous les fichiers .parquet du dossier dans un DataFrame Spark
    df = spark.read.parquet(f"{source_path}*.parquet")

    if snapshot_period == "ALL":
        return df

    # 🔍 Ajout d'une colonne contenant le chemin du fichier source pour chaque ligne du DataFrame
    df, format = df.withColumn("source_file", input_file_name()), ""

    # 🕒 Extraction de la date et de l'heure à partir du nom du fichier source
    match snapshot_period:
        case "hour":
            # Si la période est 'hour', on cherche un format incluant l'année, le mois, le jour et l'heure
            format = (r"(\d{4}-\d{2}-\d{2}-\d{2})", "yyyy-MM-dd-HH")
        case "day":
            # Si la période est 'day', on cherche une date au format année-mois-jour
            format = (r"(\d{4}-\d{2}-\d{2})", "yyyy-MM-dd")
        case "month":
            # Si la période est 'month', on cherche un format année-mois
            format = (r"(\d{4}-\d{2})", "yyyy-MM")
        case "year":
            # Si la période est 'year', on cherche uniquement l'année
            format = (r"(\d{4})", "yyyy")

    # 📝 Extraction de la date correspondant au format spécifié
    df = df.withColumn("datetime", regexp_extract("source_file", format[0], 1))

    # ⏳ Conversion de la date extraite en format TIMESTAMP Spark
    df = df.withColumn("TIMESTAMP", to_timestamp("datetime", format[1]))

    # 🗑️ Suppression des colonnes temporaires inutiles après extraction
    df = df.drop("source_file").drop("datetime")

    return df