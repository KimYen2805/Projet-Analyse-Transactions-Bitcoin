# Script pour générer des graphiques en camembert (Pie charts) à partir de données de transactions Bitcoin

# Importer les bibliothèques nécessaires
import pandas as pd
from pyspark.sql import SparkSession
import os
import plotly.graph_objects as go
import plotly.express as px

# Initialiser Spark
spark = SparkSession.builder.appName("Visualisation Bitcoin").getOrCreate()

# Charger les données
# Remplacez le chemin par le chemin de votre fichier Parquet 
df = spark.read.parquet("/salade3fruits/data_files/aggregated_by_hour/aggregated_by_hour.snappy.parquet")

# Créer le dossier de sortie
output_dir = "/salade3fruits/data_files/charts_pie_by_day"
os.makedirs(output_dir, exist_ok=True)

# Récupérer toutes les dates uniques disponibles
unique_dates = df.select("year", "month", "day").distinct().collect()

def create_piechart_by_date(date, df):
    """
    Crée un graphique en camembert (Pie chart) basé sur la date choisie.
    :param date: La date choisie au format (YYYY-MM-DD)
    :return: Le graphique au format HTML
    """
    if not date:
        return "Erreur: La date fournie est invalide."
    
    # Filtrer les données en fonction de l'année, du mois et du jour
    df_filtered = df.filter((df.year == int(date[:4])) & 
                            (df.month == int(date[5:7])) & 
                            (df.day == int(date[8:10])))

    # Convertir en Pandas DataFrame
    pandas_df = df_filtered.toPandas()

    # Créer un DataFrame contenant toutes les heures (0 à 23) avec 0 transaction par défaut
    full_hours = pd.DataFrame({'hour': list(range(24)), 'transaction_count': [0] * 24})

    if not pandas_df.empty:
        # Regrouper par heure et sommer le nombre de transactions
        hour_counts = pandas_df.groupby('hour')['transaction_count'].sum().reset_index()

        # Convertir les heures et transactions en entier
        hour_counts['hour'] = hour_counts['hour'].astype(int)
        hour_counts['transaction_count'] = hour_counts['transaction_count'].astype(int)

        # Fusionner avec le DataFrame contenant toutes les heures
        
        hour_counts = full_hours.merge(hour_counts, on='hour', how='left', suffixes=('', '_real'))

        # Remplacer les valeurs NaN par 0 (pour les heures sans transaction)
        hour_counts['transaction_count'] = hour_counts['transaction_count_real'].fillna(0).astype(int)
        hour_counts = hour_counts[['hour', 'transaction_count']]
        
    else:
        # Si la journée n'a aucune transaction, utiliser full_hours directement pour afficher 24 heures 
        hour_counts = full_hours

    # Trier par heure croissante
    hour_counts_sorted = hour_counts.sort_values(by='hour', ascending=True)

    # Normaliser pour la palette de couleurs
    max_value = hour_counts_sorted['transaction_count'].max()
    if max_value > 0:
        hour_counts_sorted['normalized_count'] = hour_counts_sorted['transaction_count'] / max_value
    else:
        hour_counts_sorted['normalized_count'] = 0
    
    # Palette de couleurs
    colorscale = px.colors.sequential.Plasma
    color_shades = [colorscale[int(round(i * (len(colorscale) - 1)))] 
                    for i in hour_counts_sorted['normalized_count']]
    # Les couleurs plutot bleus c'est pour les heures avec moins de transactions
    # Les couleurs plutot jaunes c'est pour les heures avec plus de transactions
    # Rotation du graphique pour aligner 0h en haut
    rotation_angle =0

    # Créer le graphique en camembert
    fig = go.Figure(go.Pie(
        labels=[f"{row['hour']}h" for _, row in hour_counts_sorted.iterrows()],
        values=[1] * 24,
        marker=dict(colors=color_shades, line=dict(color='white', width=2)),  # Bordure
      text=[f"{int(row['hour'])}h<br>{int(row['transaction_count'])}" 
      for _, row in hour_counts_sorted.iterrows()],
        textinfo="text",  # Affichage personnalisé
        textposition="inside",  # Affichage dans les secteurs
        textfont=dict(color="white"),
        hoverinfo="skip",  # Désactiver le survol
        showlegend=False,  # Pas de légende
        direction='clockwise',  # Corrige l'orientation
        rotation=rotation_angle  # Appliquer la rotation
    ))
    
    fig.update_layout(
        paper_bgcolor="#212529",
        font=dict(color="white"),
        margin=dict(t=30, b=30, l=30, r=30)
    )

    # Retourner le graphique sous forme de HTML
    return fig.to_html(full_html=False, include_plotlyjs='cdn')

# Fonction pour formater les dates en 'YYYY-MM-DD'
def format_date(year, month, day):
    return f"{year:04d}-{month:02d}-{day:02d}"

# Génération des graphiques pour chaque date
for row in unique_dates:
    date_str = format_date(row['year'], row['month'], row['day'])
    print(f"Génération du graphique pour : {date_str}")
    
    try:
        html_content = create_piechart_by_date(date_str, df)
        if "Erreur" in html_content:
            print(f"  {html_content}")
            continue
        # Sauvegarde du fichier HTML
        output_path = os.path.join(output_dir, f"graph_{date_str}.html")
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f" Graphique sauvegardé : {output_path}")
    except Exception as e:
        print(f" Erreur pour {date_str} : {e}")

