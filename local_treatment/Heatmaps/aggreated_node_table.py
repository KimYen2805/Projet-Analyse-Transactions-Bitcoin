from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from spark_utils import create_spark_session, save_to_parquet

# Créer une session Spark
spark = create_spark_session("Aggregate Node Table Daily")

# Chemin vers le fichier nodetable
nodetable_path = "  orbitaal-nodetable.snappy.parquet"
df = spark.read.parquet(nodetable_path)

# Créer les colonnes FIRST_DATE et LAST_DATE au format "yyyy-MM-dd"
df = df.withColumn("FIRST_DATE", F.from_unixtime(F.col("FIRST_TIMESTAMP"), "yyyy-MM-dd"))
df = df.withColumn("LAST_DATE", F.from_unixtime(F.col("LAST_TIMESTAMP"), "yyyy-MM-dd"))

# Grouper les données par date de début (FIRST_DATE)
df_start = df.groupBy("FIRST_DATE").agg(
    F.count("*").alias("started_count")
)

# Grouper les données par date de fin (LAST_DATE) et calculer la moyenne de BALANCE_SATOSHI
df_end = df.groupBy("LAST_DATE").agg(
    F.count("*").alias("terminated_count"),
    F.avg("BALANCE_SATOSHI").alias("avg_balance_satoshi")
)

# Joindre les deux DataFrames par date (outer join pour inclure toutes les dates avec données)
df_agg = df_start.join(df_end, df_start.FIRST_DATE == df_end.LAST_DATE, how="outer") \
    .select(
        F.coalesce(df_start.FIRST_DATE, df_end.LAST_DATE).alias("date"),
        F.coalesce(df_end.terminated_count, F.lit(0)).alias("terminated_count"),
        F.coalesce(df_start.started_count, F.lit(0)).alias("started_count"),
        df_end.avg_balance_satoshi
    )

# Enregistrer le résultat dans un fichier Parquet (fichier unique, compression snappy)
save_to_parquet(df_agg, "aggregated_nodetable_daily")

spark.stop()
