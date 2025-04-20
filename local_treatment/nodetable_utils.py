from pyspark.sql import SparkSession
from pyspark.sql.functions import col
from dotenv import load_dotenv
from spark_utils import *


def load_walletexplorer_data(spark: SparkSession, source_path: str):
    """
    Charge et filtre Nodetable pour ne garder que les entités ayant un nom défini dans WalletExplorer.
    
    :param spark: SparkSession utilisée pour lire les fichiers.
    :param source_path: Chemin vers les fichiers parquet contenant les données.
    :return: DataFrame filtré avec uniquement les colonnes ID et NAME provenant de WalletExplorer
    """
    df = spark.read.parquet(f"{source_path}")
    df = df.select("ID", "NAME") \
        .withColumn("ID", col("ID").cast("string")) \
        .filter(col("NAME") != col("ID")) \
        .dropDuplicates() \
        .withColumn("ID", col("ID").cast("int")) \
        .orderBy("ID") \
        .withColumn("ID", col("ID").cast("string"))
    return df

def export_to_javascript(df, output_path: str):
    """
    Exporte un DataFrame Spark sous forme d'objet JS dans un fichier .js.

    Le format sera :
    const walletexplorer = {
        "ID1": "Name1",
        "ID2": "Name2",
        ...
    };

    :param df: DataFrame Spark contenant les colonnes "ID" et "NAME"
    :param output_path: Chemin du fichier de sortie (.js)
    """
    data = df.select("ID", "NAME").collect()
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("const walletexplorer = {\n")
        for row in data:
            f.write(f'    "{row["ID"]}": "{row["NAME"]}",\n')
        f.write("};\n")
    print(f"✅ Fichier sauvegardé : {output_path}")


def main():
    load_dotenv()
    spark = create_spark_session("Bitcoin")
    df = load_walletexplorer_data(spark, os.getenv("NODETABLE_PATH"))
    export_to_javascript(df, os.getenv("WALLETEXPLORER_JSONJS"))
    save_to_parquet(df, os.getenv("WALLETEXPLORER_PARQUET"))
    print("✅ Un .parquet et un .js contenant les noeuds identifiés sur WalletExplorer ont été créés.")


if __name__ == "__main__":
    main()