import os
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from pyspark.sql import SparkSession

# Initialiser une session Spark
spark = SparkSession.builder.appName("Visualisation Bitcoin").getOrCreate()

# Chemin vers le fichier de données au format Parquet
chemin_fichier = "/home/kimyen/salade3fruits/bitcoin_web/data/aggregated_by_hour.snappy.parquet"
df = spark.read.parquet(chemin_fichier)

# Conversion du DataFrame Spark en DataFrame Pandas pour faciliter la manipulation
transactions_par_heure = df.select("hour", "transaction_count").toPandas()

# Créer un dossier de sortie pour enregistrer le graphique
dossier_sortie = "graphique_sortie"
os.makedirs(dossier_sortie, exist_ok=True)

# Fonction pour générer un diagramme camembert basé sur les transactions horaires

def generer_pie_clustering(transactions_par_heure: pd.DataFrame) -> str:
    # Créer une copie du DataFrame pour éviter de modifier l'original
    transactions_par_heure = transactions_par_heure.copy()

    # Calculer le total des transactions par heure et trier par ordre décroissant
    transactions_par_heure_sorted = transactions_par_heure.groupby("hour")["transaction_count"].sum().reset_index()
    transactions_par_heure_sorted = transactions_par_heure_sorted.sort_values(by="transaction_count", ascending=False)

    # Regrouper les heures par paquets de 3 pour créer 8 groupes (3 heures par groupe)
    grouped = []
    for i in range(0, len(transactions_par_heure_sorted), 3):
        group = transactions_par_heure_sorted.iloc[i:i+3]# Prendre 3 heures consécutives
        label_group = ", ".join(group["hour"].astype(str)) + "h"#Créer une étiquette pour le groupe d'heures
        total_transactions = group["transaction_count"].sum()#calculer le total des transactions pour le groupe

        # Créer un texte d'infobulle avec le détail des transactions par heure
        heures_detail = "<br>".join([
            f"{hour}h : {count} transactions"
            for hour, count in zip(group["hour"], group["transaction_count"])
        ])
        hovertext = (
            f"<b>Heures :</b> {label_group}<br>"
            f"<b>Détails :</b><br>{heures_detail}<br>"
            f"<b>Total :</b> {total_transactions} transactions"
        )

        grouped.append({
            "label": label_group,
            "transaction_count": total_transactions,
            "hover": hovertext
        })
    # Créer un DataFrame Pandas à partir des groupes
    grouped_df = pd.DataFrame(grouped)
    # Triez les groupes par nombre de transactions pour attribuer les couleurs
    grouped_df = grouped_df.sort_values(by="transaction_count")
    # Attribuez les couleurs en fonction du nombre de transactions
    colors = px.colors.sequential.Plasma
    color_indices = [int(i * (len(colors)-1) / (len(grouped_df)-1)) for i in range(len(grouped_df))]
    color_scale = [colors[i] for i in color_indices]


    # Créer le graphique camembert avec Plotly
    fig = go.Figure(go.Pie(
        labels=grouped_df["label"],  # Affichage des heures
        values=grouped_df["transaction_count"],
        hovertext=grouped_df["hover"],  # Texte à afficher au survol
        hoverinfo="text",  
        textinfo="label+percent",  # Affiche l'étiquette et le pourcentage
        textposition="inside",
        marker=dict(
            colors=color_scale,
            line=dict(color='white', width=2)  
        ),
        direction="clockwise",  
        rotation=0  
    ))

    # Configuration de la mise en page du graphique
    fig.update_layout(
        title="Répartition des transactions par 8 groupes d'heures",
        font=dict(color="white"),
        paper_bgcolor="#212529",
        margin=dict(t=60, b=40),
        showlegend=False
    )

    # Exporter le graphique en HTML 
    return fig.to_html(full_html=False, include_plotlyjs='cdn')

# Générer le graphique HTML
html_chart = generer_pie_clustering(transactions_par_heure)

# Enregistrer le fichier HTML dans le dossier de sortie
chemin_sortie = os.path.join(dossier_sortie, "camembert_groupes_heures.html")
with open(chemin_sortie, "w") as f:
    f.write(html_chart)

# Message de confirmation
print(f"Camembert généré avec succès : {chemin_sortie}")
