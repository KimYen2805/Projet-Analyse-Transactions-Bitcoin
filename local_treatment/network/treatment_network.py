from pyspark.sql.functions import col, count, coalesce
import pandas as pd
from dotenv import load_dotenv
import sys
import os
# La ligne ci-dessous est nécessaire pour importer spark_utils qui est dans le dossier parent
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from spark_utils import *

def generate_degrees_df(df):
    """
    Cette fonction calcule les degrés entrants et sortants pour chaque adresse 
    (SRC_ID et DST_ID), et retourne un DataFrame avec la somme des deux degrés 
    ainsi qu'un tri décroissant par la somme des degrés.

    Args:
    df (DataFrame): Le DataFrame contenant les transactions, avec les colonnes 
                    "SRC_ID" et "DST_ID".

    Returns:
    DataFrame: Un DataFrame avec les colonnes "ID", "OUT_DEGREE", "IN_DEGREE" et "DEGREES", 
               trié par la colonne "DEGREES" de manière décroissante.
    """
    
    # Calcul du OUT_DEGREE (degré sortant) en comptant les occurrences par SRC_ID
    df_out_degrees = df.groupBy("SRC_ID").agg(count("*").alias("OUT_DEGREE"))
    
    # Calcul du IN_DEGREE (degré entrant) en comptant les occurrences par DST_ID
    df_in_degrees = df.groupBy("DST_ID").agg(count("*").alias("IN_DEGREE"))
    
    # Jointure des deux résultats (OUT_DEGREE et IN_DEGREE) sur les ID
    df_degrees = df_out_degrees.join(
        df_in_degrees, df_out_degrees["SRC_ID"] == df_in_degrees["DST_ID"], "full_outer") \
        .withColumn("ID", coalesce(col("SRC_ID"), col("DST_ID"))) \
        .fillna(0, subset=["OUT_DEGREE", "IN_DEGREE"]) \
        .select(col("ID"), col("OUT_DEGREE"), col("IN_DEGREE"))
    
    # Ajout de la colonne DEGREES qui est la somme des degrés entrants et sortants
    df_degrees = df_degrees.withColumn("DEGREES", col("OUT_DEGREE") + col("IN_DEGREE"))
    
    # Tri décroissant du DataFrame selon la colonne DEGREES
    df_degrees = df_degrees.sort(col("DEGREES").desc())
    
    return df_degrees


def generate_transaction_graph_df(transactions_df, degrees_df, limit):

    # Sélectionner uniquement les IDs des nœuds avec une limite
    nodes_df = degrees_df.select("ID").limit(limit)
    
    # Alias pour éviter les conflits de noms lors des jointures
    src_nodes = nodes_df.alias("src_nodes")
    dst_nodes = nodes_df.alias("dst_nodes")

    # Filtrer les transactions en gardant uniquement celles dont le SRC_ID est dans nodes_df
    filtered_by_src = transactions_df.join(src_nodes, transactions_df.SRC_ID == col("src_nodes.ID"), "inner") \
        .select(transactions_df["*"])

    # Filtrer à nouveau pour ne garder que celles dont le DST_ID est aussi dans nodes_df
    filtered_transactions = filtered_by_src.join(dst_nodes, filtered_by_src.DST_ID == col("dst_nodes.ID"), "inner") \
        .select(transactions_df["*"])

    return filtered_transactions

def main() :
    inputValue, date_format, date_range, dataset_path = "", None, None, ""
    load_dotenv()

    while inputValue not in ["year", "month", "day", "hour"]:
        inputValue = input("Choisissez la tempolarité (hour, day, month, year) : ").strip().lower()

    match inputValue:
        case "year":
            date_format, dataset_path = "%Y", os.getenv("SNAPSHOT_YEAR_PATH")
            date_range = pd.date_range(start="2009", end="2022", freq="YE").strftime(date_format)
        case "month":
            date_format, dataset_path = "%Y-%m", os.getenv("SNAPSHOT_MONTH_PATH")
            date_range = pd.date_range(start="2009-01", end="2021-02", freq="ME").strftime(date_format)
            
        case "day":
            date_format, dataset_path = "%Y-%m-%d", os.getenv("SNAPSHOT_DAY_PATH")
            date_range = pd.date_range(start="2009-01-03", end="2021-01-25", freq="D").strftime(date_format)
            
        case "hour":
            date_format, dataset_path = "%Y-%m-%d-%H", os.getenv("SNAPSHOT_HOUR_PATH")
            date_range = pd.date_range(start="2009-01-03", end="2009-01-26", freq="H").strftime(date_format)

    spark, limit = create_spark_session("Projet"), 25
    for date in date_range.tolist():
        try:
            path = f"{dataset_path}/orbitaal-snapshot-date-{date}-file-id-*.snappy.parquet"
            df, path_out = spark.read.parquet(path), os.getenv("NETWORK_PARQUET_PATH")
            df = df.filter((col("SRC_ID") != 0) & (col("DST_ID") != 0))
            degrees = generate_degrees_df(df).limit(limit)
            df_filtered = generate_transaction_graph_df(df, degrees, limit)
            save_to_parquet(df_filtered, f"{path_out}/{inputValue}/transaction-graph-date-{date}")
        except Exception as e:
            print(f"❌ Erreur pour la date {date} : {e} ❌")


if __name__ == "__main__":
    main()