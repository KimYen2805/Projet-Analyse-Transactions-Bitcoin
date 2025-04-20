import networkx as nx
from pyvis.network import Network
from pyspark.sql.functions import col
import pandas as pd
from dotenv import load_dotenv
import sys
import os
# La ligne ci-dessous est nécessaire pour importer spark_utils qui est dans le dossier parent
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from spark_utils import *

load_dotenv()

# Fonction pour attribuer une couleur à une transaction en fonction de sa valeur en USD
def get_edge_color(value_usd):
    """
    Attribue une couleur en fonction de la valeur d'une transaction USD.

    Args:
        value_usd (float): Valeur de la transaction en USD.

    Returns:
        str: Code couleur RGB (ex: "rgb(255, 165, 0)").
    """
    # Définition des seuils et des couleurs associées pour les transactions
    thresholds = [1, 10, 100, 1_000, 5_000, 10_000, 50_000, 100_000, 500_000, 1_000_000]
    colors = [
        "rgb(100, 100, 255)",  # Bleu foncé
        "rgb(70, 130, 180)",   # Bleu acier
        "rgb(34, 139, 34)",    # Vert forêt
        "rgb(50, 205, 50)",    # Vert clair
        "rgb(255, 215, 0)",    # Jaune doré
        "rgb(255, 255, 0)",    # Jaune clair
        "rgb(255, 165, 0)",    # Orange
        "rgb(255, 140, 0)",    # Orange foncé
        "rgb(255, 69, 0)",     # Rouge vif
        "rgb(139, 0, 0)"       # Rouge très foncé
    ]
    
    # Parcours des seuils et des couleurs pour déterminer la couleur correspondant à la valeur de la transaction
    for threshold, color in zip(thresholds, colors):
        if value_usd < threshold:
            return color
    # Retourne une couleur par défaut si la valeur dépasse le plus grand seuil
    return "rgb(64, 0, 0)"

# Fonction pour générer et afficher un graphe des transactions
def plot_transaction_graph(spark, df, output_html="transaction_graph.html"):
    """
    Génère un graphe orienté des transactions à partir d'un DataFrame Spark
    et l'affiche sous forme de fichier HTML interactif avec Pyvis.
    
    Args:
        df (DataFrame): DataFrame Spark contenant les colonnes SRC_ID, DST_ID, VALUE_USD.
        output_html (str): Nom du fichier HTML de sortie.
    """
    
    # Conversion du DataFrame Spark en une liste d'arêtes (src, dst, value_usd)
    edges = df.select("SRC_ID", "DST_ID", "VALUE_USD").collect()
    
    # Création d'un graphe orienté vide avec NetworkX
    graph = nx.DiGraph()
    
    # Ajout des arêtes au graphe avec leurs valeurs de transaction
    for row in edges:
        src, dst, value_usd = row
        graph.add_edge(src, dst, value_usd=value_usd)
    
    # Création du graphe interactif avec Pyvis
    net = Network(directed=True, notebook=True, height='99vh', width='100%', 
                  font_color="black", bgcolor="#212529")
    # Importation du graphe NetworkX dans Pyvis
    net.from_nx(graph)
    net.repulsion()

    walletexplorer = spark.read.parquet(f"{os.getenv("WALLETEXPLORER_PARQUET")}.snappy.parquet")
    walletexplorer = walletexplorer.withColumn("ID", col("ID").cast("int"))
    walletexplorerDict = {row['ID']:row['NAME'] for row in walletexplorer.collect()}

    # Configuration de l'apparence des nœuds (noeuds représentent les adresses)
    for node in net.nodes:
        resultWalletExplorer = walletexplorerDict.get(node['id'])
        node["title"] = f"ID: {node['id']}"  # Affiche l'ID du nœud au survol
        node["title"] += f"\nNAME: {resultWalletExplorer}"if resultWalletExplorer else ""
        node["color"] = 'red' if resultWalletExplorer else 'white'
        node['borderWidth'] = 2  # Épaisseur de la bordure du nœud
        node['borderColor'] = '#DFFF00'  # Couleur de la bordure
        node['highlight'] = {'background': '#FF6347', 'border': '#008000'}  # Style de surbrillance du nœud

    # Configuration de l'apparence des arêtes (représentent les transactions)
    for edge in net.edges:
        usd_value = graph[edge['from']][edge['to']].get("value_usd")
        edge['color'] = get_edge_color(usd_value)  # Attribution de la couleur en fonction de la valeur de la transaction
        edge['title'] = f"USD: {usd_value:.2f}"  # Affiche la valeur de la transaction au survol de l'arête
    
    # Sauvegarde du graphe interactif sous forme de fichier HTML
    net.write_html(output_html)
    print(f"✅ Graphique enregistré sous {output_html}")


def main() :
    inputValue, date_format, date_range, dataset_path = "", None, None, ""
    load_dotenv()

    while inputValue not in ["year", "month", "day", "hour"]:
        inputValue = input("Choisissez la tempolarité (hour, day, month, year) : ").strip().lower()

    match inputValue:
        case "year":
            date_format = "%Y"
            date_range = pd.date_range(start="2009", end="2022", freq="YE").strftime(date_format)
        case "month":
            date_format = "%Y-%m"
            date_range = pd.date_range(start="2009-01", end="2021-02", freq="ME").strftime(date_format)
            
        case "day":
            date_format = "%Y-%m-%d"
            date_range = pd.date_range(start="2009-01-03", end="2021-01-25", freq="D").strftime(date_format)
            
        case "hour":
            date_format = "%Y-%m-%d-%H"
            date_range = pd.date_range(start="2009-01-03", end="2009-01-26", freq="H").strftime(date_format)

    spark = create_spark_session("Projet")
    path_parquet, path_graph = os.getenv("NETWORK_PARQUET_PATH"), os.getenv("NETWORK_GRAPH_PATH")
    os.makedirs(f"{path_graph}/{inputValue}", exist_ok=True)
    for date in date_range.tolist():
        try:
            path = f"{path_parquet}/{inputValue}/transaction-graph-date-{date}.snappy.parquet"
            df = spark.read.parquet(path).filter((col("SRC_ID") != 0) & (col("DST_ID") != 0))
            plot_transaction_graph(spark, df, f"{path_graph}/{inputValue}/transaction-graph-date-{date}.html")
        except Exception as e:
            print(f"❌ Erreur pour la date {date} : {e} ❌")


if __name__ == "__main__":
    main()