from pyspark.sql.functions import col, sum, count, min, max, avg, stddev_samp
from spark_utils import *
import plotly.graph_objects as go
from dotenv import load_dotenv

def aggregate_transactions(df):
    """
    Agrège les transactions par TIMESTAMP et calcule plusieurs métriques statistiques :

    - TOTAL_SATOSHI : Somme des valeurs en satoshis
    - MIN_SATOSHI : Valeur minimale en satoshis
    - MAX_SATOSHI : Valeur maximale en satoshis
    - AVERAGE_SATOSHI : Moyenne des valeurs en satoshis
    - STDDEV_SATOSHI : Écart-type des valeurs en satoshis
    - TOTAL_USD : Somme des valeurs en dollars USD
    - MIN_USD : Valeur minimale en USD
    - MAX_USD : Valeur maximale en USD
    - AVERAGE_USD : Moyenne des valeurs en USD
    - STDDEV_USD : Écart-type des valeurs en USD
    - NUMBER_TRANSACTIONS : Nombre total de transactions

    Seules les transactions valides (SRC_ID > 0 et DST_ID > 0) sont prises en compte.

    :param df: DataFrame Spark contenant les transactions avec les colonnes :
               ['SRC_ID', 'DST_ID', 'VALUE_SATOSHI', 'VALUE_USD', 'TIMESTAMP']
    :return: DataFrame Spark agrégé par TIMESTAMP, trié par ordre chronologique.
    """
    # Filtrage des transactions pour ne garder que celles avec un SRC_ID et DST_ID valides (> 0)
    df_result = df.filter((col("DST_ID") > 0) & (col("SRC_ID") > 0))
    # Agrégation des transactions par TIMESTAMP
    df_result = df_result.groupBy("TIMESTAMP").agg(
        sum("VALUE_SATOSHI").alias("TOTAL_SATOSHI"),
        min("VALUE_SATOSHI").alias("MIN_SATOSHI"),
        max("VALUE_SATOSHI").alias("MAX_SATOSHI"),
        avg("VALUE_SATOSHI").alias("AVERAGE_SATOSHI"),
        stddev_samp("VALUE_SATOSHI").alias("STDDEV_SATOSHI"),
        sum("VALUE_USD").alias("TOTAL_USD"),
        min("VALUE_USD").alias("MIN_USD"),
        max("VALUE_USD").alias("MAX_USD"),
        avg("VALUE_USD").alias("AVERAGE_USD"),
        stddev_samp("VALUE_USD").alias("STDDEV_USD"),
        count("*").alias("NUMBER_TRANSACTIONS"))

    # Les lignes du DataFrame sont triées par ordre croissant de la date
    df_result = df_result.orderBy(col("TIMESTAMP").asc())

    return df_result

def create_interactive_plot(df, path_out):
    """
    Affiche un graphique affichant diverses métriques calculées sur les snapshots
    
    Le graphique présente les métriques suivantes :
    - Nombre de transactions
    - Moyenne, écart-type, valeur minimale et maximale des transactions en satoshis
    - Moyenne, écart-type, valeur minimale et maximale des transactions en USD

    :param df: DataFrame Pandas contenant les données avec les colonnes 
    :param path_out: String contenant le chemin de destination HTML généré
    ['TIMESTAMP', 'NUMBER_TRANSACTIONS', 'AVERAGE_SATOSHI', 'STDDEV_SATOSHI', 
    'MAX_SATOSHI', 'MIN_SATOSHI', 'AVERAGE_USD', 'STDDEV_USD', 'MAX_USD', 'MIN_USD']
    """
    layout = dict(
        hoversubplots="axis",  # Affichage des valeurs au survol des axes
        title=dict(text="Principales métriques calculées sur les snapshots"),  # Titre du graphique
        hovermode="x",  # Activation du survol horizontal
        grid=dict(rows=3, columns=1),  # Organisation en 3 lignes et 1 colonne
        yaxis=dict(title="Nombre de Transactions"),  # Axe Y1
        yaxis2=dict(title="Valeur en Satoshi"),  # Axe Y2
        yaxis3=dict(title="Valeur en USD")  # Axe Y3
    )

    # 📊 Définition des métriques à afficher et leur association aux axes Y
    graphs_params = [
        ("NUMBER_TRANSACTIONS", "y1"),  # Nombre de transactions sur Y1
        ("AVERAGE_SATOSHI", "y2"),  # Moyenne en Satoshi sur Y2
        ("STDDEV_SATOSHI", "y2"),  # Écart-type en Satoshi sur Y2
        ("MAX_SATOSHI", "y2"),  # Valeur max en Satoshi sur Y2
        ("MIN_SATOSHI", "y2"),  # Valeur min en Satoshi sur Y2
        ("AVERAGE_USD", "y3"),  # Moyenne en USD sur Y3
        ("STDDEV_USD", "y3"),  # Écart-type en USD sur Y3
        ("MAX_USD", "y3"),  # Valeur max en USD sur Y3
        ("MIN_USD", "y3")  # Valeur min en USD sur Y3
    ]

    # 📈 Création des séries de données pour le graphique interactif
    data = [
        go.Scatter(
            x=df["TIMESTAMP"],  # Axe X : timestamp des snapshots
            y=df[col_name],  # Axe Y : métrique associée
            name=col_name,  # Nom de la courbe affichée dans la légende
            yaxis=y_axis  # Attribution à l'axe Y correspondant
        ) for col_name, y_axis in graphs_params
    ]

    # 🖼️ Création et affichage du graphique
    fig = go.Figure(data=data, layout=layout)
    fig.write_html(path_out)
    print(f"✅ Le graphique a été sauvegardé à l'adresse {path_out}.")


def main():
    inputValue = ""
    load_dotenv()

    while inputValue not in ["hour", "day", "month", "year"]:
        inputValue = input("Indiquez la snapshot que vous souhaitez chargée (hour, day, month, year) : ").strip().lower()

    path_out, path_in = os.getenv("SNAPSHOT_STATISTICS_GRAPH"), ""
    match inputValue:
        case "hour":
            path_in = os.getenv("SNAPSHOT_HOUR_PATH")
        case "day":
            path_in = os.getenv("SNAPSHOT_DAY_PATH")
        case "month":
            path_in = os.getenv("SNAPSHOT_MONTH_PATH")
        case "year" :
            path_in = os.getenv("SNAPSHOT_YEAR_PATH")
    spark = create_spark_session("Bitcoin Projet")
    create_interactive_plot(aggregate_transactions(load_snapshot(spark, path_in)).toPandas(), path_out)


if __name__ == "__main__":
    main()