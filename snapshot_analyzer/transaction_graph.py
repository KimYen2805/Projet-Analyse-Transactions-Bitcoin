import networkx as nx
from pyvis.network import Network
from spark_utils import create_spark_session
from pyspark.sql.functions import col

# Définition du chemin du fichier CSV et du nombre limite de transactions à analyser
csv_path, limit = "data_files/orbitaal-snapshot-2016_07_08.csv", 200

# Création d'une session Spark pour l'analyse des données
spark = create_spark_session("Bitcoin Analyzer")

# Chargement du fichier CSV dans un DataFrame Spark, en inférant les types de données
df = spark.read.csv(csv_path, header=True, inferSchema=True)

# Filtrage des transactions où l'ID source ou destination est égal à 0 (transactions invalides)
df = df.filter((col("SRC_ID") != 0) & (col("DST_ID") != 0))

# Limitation du nombre de transactions à analyser pour l'affichage
df = df.limit(limit)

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
    net = Network(directed=True, notebook=True, height='100vh', width='100%', 
                  font_color="black", bgcolor="#222222")
    # Importation du graphe NetworkX dans Pyvis
    net.from_nx(graph)
    
    # Configuration de l'apparence des nœuds (noeuds représentent les adresses)
    for node in net.nodes:
        node["title"] = f"ID: {node['id']}"  # Affiche l'ID du nœud au survol
        node["color"] = 'white'  # Couleur de fond du nœud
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
    print(f"Graphique enregistré sous {output_html}")

# Appel de la fonction pour générer et afficher le graphe
plot_transaction_graph(df)
