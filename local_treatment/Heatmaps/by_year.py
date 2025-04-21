import pandas as pd
import plotly.graph_objects as go
from plotly.io import to_html

# Chargement des deux fichiers Parquet
df_day = pd.read_parquet("aggregated_by_day_with_pct.parquet")
df_node = pd.read_parquet("aggregated_nodetable_with_pct.parquet")

# Fusion sur Année, Mois, Jour
df = pd.merge(df_day, df_node, on=["Année", "Mois", "Jour"], how="left")

# Liste complète des métriques à afficher
metrics = [
    "Nombre de transactions", "Moyenne USD", "Moyenne Satoshi", "Satoshi total",
    "started_count", "terminated_count", "avg_balance_satoshi"
]

# Palette de couleurs personnalisée
colorscale = [
    [0.0, "#1e2d3a"],
    [0.01, "#472f7d"],
    [0.3, "#a6366f"],
    [0.6, "#f89441"],
    [1.0, "#f9d057"]
]

# Boucle sur les années
for annee in range(2009, 2022):
    df_y = df[df["Année"] == annee]
    traces = []
    labels = []

    for metric in metrics:
        for mode in ["valeurs", "%"]:
            col = metric if mode == "valeurs" else f"{metric} (%)"
            pivot = df_y.pivot(index="Mois", columns="Jour", values=col).reindex(index=range(1, 13), columns=range(1, 32))
            z_filled = pivot.fillna(0)

            # Ne pas re-multiplier si déjà en décimal
            z_scaled = z_filled * 100 if mode == "%" else z_filled
            zmax = z_scaled.values.max()

            # Génération du texte de survol
            hover = [[
                f"Mois: {y}<br>Jour: {x}<br>{metric}: {df_y[(df_y['Mois']==y)&(df_y['Jour']==x)][metric].sum():,.0f}"
                + (f"<br>Proportion: {df_y[(df_y['Mois']==y)&(df_y['Jour']==x)][f'{metric} (%)'].sum() * 100:.1f}%" if mode == "%" else "")
                if z_scaled.iloc[i, j] != 0 else "Mois: {y}<br>Jour: {x}<br>Pas de données"
                for j, x in enumerate(pivot.columns)] for i, y in enumerate(pivot.index)
            ]

            traces.append(go.Heatmap(
                z=z_scaled.values,
                x=[str(j) for j in pivot.columns],
                y=[str(i) for i in pivot.index],
                colorscale=colorscale,
                zmin=0,
                zmax=zmax,
                hovertext=hover,
                hoverinfo="text",
                colorbar=dict(title=f"{metric} ({mode})" if mode == "%" else metric)
            ))
            labels.append(f"{metric} ({mode})")

    # Création du graphique avec menu déroulant
    fig = go.Figure(data=traces)
    for i in range(1, len(traces)):
        fig.data[i].visible = False

    fig.update_layout(
        
        xaxis_title="Jour", yaxis_title="Mois",
        plot_bgcolor="#212529", paper_bgcolor="#212529",
        font=dict(color="#dee2e6"),
        xaxis=dict(color="#dee2e6"),
        yaxis=dict(color="#dee2e6"),
        hoverlabel=dict(bgcolor="#2a2a2a", font_color="#dee2e6"),
        margin=dict(l=80, r=150, t=100, b=100),
        updatemenus=[{
            "buttons": [{"label": labels[i], "method": "update",
                         "args": [{"visible": [j==i for j in range(len(traces))]}]} for i in range(len(labels))],
            "x": 0.01, "y": 1.15, "xanchor": "left", "yanchor": "top",
            "bgcolor": "#343a40", "font": {"color": "#dee2e6"}
        }]
    )

    html = to_html(fig, include_plotlyjs=True, full_html=True)
    with open(f"heatmap_{annee}.html", "w", encoding="utf-8") as f:
        f.write(html)


