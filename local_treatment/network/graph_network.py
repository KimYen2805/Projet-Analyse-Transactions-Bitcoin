import networkx as nx
from pyvis.network import Network
from spark_utils import create_spark_session
from pyspark.sql.functions import col
import pandas as pd
from dotenv import load_dotenv
import os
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
def plot_transaction_graph(df, output_html="transaction_graph.html"):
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
    net.show(output_html)
    print(f"✅ Graphique enregistré sous {output_html}")

# 🛠️ Initialisation de Spark
date_range = pd.date_range(start="2008-01-03", end="2022-01-25", freq="Y").strftime("%Y").tolist()
spark = create_spark_session("Projet")
for date in date_range:
    try:
        root_path, sub_path, limit = "/home/romain/Bureau/salade3fruits", "/data_files/transaction-graph/year/", 25
        path = f"{root_path}{sub_path}transaction-graph-date-{date}.snappy.parquet"
        df = spark.read.parquet(path)
        df = df.filter((col("SRC_ID") != 0) & (col("DST_ID") != 0))

        plot_transaction_graph(df, f"data_files/transaction-graph-html/year/transaction-graph-date-{date}.html")
    except Exception as e:
        print("❌", date, e)
