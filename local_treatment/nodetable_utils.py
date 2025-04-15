from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from spark_utils import *

def load_walletexplorer_data(spark: SparkSession, source_path: str):
    """
    Charge et filtre Nodetable pour ne garder que les entités ayant un nom défini dans WalletExplorer.
    
    :param spark: SparkSession utilisée pour lire les fichiers.
    :param source_path: Chemin vers les fichiers parquet contenant les données.
    :return: DataFrame filtré avec uniquement les colonnes ID et NAME provenant de WalletExplorer
    """
    df = spark.read.parquet(f"{source_path}")
    df = df.withColumn("ID", col("ID").cast("string"))
    return df.filter(col("NAME") != col("ID")).select("ID", "NAME").dropDuplicates()

spark = create_spark_session("Bitcoin")

df = load_walletexplorer_data(spark, "/home/romain/Bureau/NODE_TABLE")
df.show()