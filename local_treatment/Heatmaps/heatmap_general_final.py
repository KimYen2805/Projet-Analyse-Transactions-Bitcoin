
import pandas as pd
import plotly.graph_objects as go
from plotly.io import to_html

df_day = pd.read_parquet("aggregated_by_day_with_pct.parquet")
df_node = pd.read_parquet("aggregated_nodetable_with_pct.parquet")

df = pd.merge(df_day, df_node, on=["Année", "Mois", "Jour"], how="left")

agg = df.groupby(["Année", "Mois"]).sum(numeric_only=True).reset_index()


agg = agg[agg["Année"] < 2021]

metrics = [
    "Nombre de transactions", "Moyenne USD", "Moyenne Satoshi", "Satoshi total",
    "started_count", "terminated_count", "avg_balance_satoshi"
]

colorscale = [
    [0.0, "#1e2d3a"],
    [0.01, "#472f7d"],
    [0.3, "#a6366f"],
    [0.6, "#f89441"],
    [1.0, "#f9d057"]
]

traces = []
labels = []

for metric in metrics:
    for mode in ["valeurs", "%"]:
        col = metric
        pivot = agg.pivot(index="Année", columns="Mois", values=metric).reindex(columns=range(1, 13))
        if mode == "%":
            pivot_pct = pivot.div(pivot.sum(axis=1), axis=0) * 100
            z = pivot_pct.fillna(0)
            zmax = z.values.max()
            title = f"{metric} (%)"
        else:
            z = pivot.fillna(0)
            zmax = z.values.max()
            title = metric

        z_masked = [[val if val > 0 else -1 for val in row] for row in z.values]

        hover = [[
            f"Année: {y}<br>Mois: {x}<br>{metric}: {pivot.loc[y, x]:,.0f}"
            + (f"<br>Proportion: {pivot_pct.loc[y, x]:.1f}%" if mode == "%" else "")
            if z_masked[i][j] != -1 else
            f"Année: {y}<br>Mois: {x}<br>Pas de données"
            for j, x in enumerate(pivot.columns)] for i, y in enumerate(pivot.index)
        ]

        trace = go.Heatmap(
            z=z_masked,
            x=[str(m) for m in pivot.columns],
            y=[str(a) for a in pivot.index],
            colorscale=colorscale,
            zmin=0,
            zmax=zmax,
            hovertext=hover,
            hoverinfo="text",
            colorbar=dict(title=title)
        )

        traces.append(trace)
        labels.append(f"{metric} ({mode})")

fig = go.Figure(data=traces)
for i in range(1, len(traces)):
    fig.data[i].visible = False

fig.update_layout(
    
    xaxis_title="Mois", yaxis_title="Année",
    plot_bgcolor="#212529", paper_bgcolor="#212529",
    font=dict(color="#dee2e6"),
    xaxis=dict(color="#dee2e6"),
    yaxis=dict(color="#dee2e6"),
    hoverlabel=dict(bgcolor="#2a2a2a", font_color="#dee2e6"),
    margin=dict(l=80, r=150, t=100, b=100),
    updatemenus=[{
        "buttons": [{"label": labels[i], "method": "update",
                     "args": [{"visible": [j==i for j in range(len(traces))]}]} for i in range(len(labels))],
        "x": 0.01, "y": 1.15,
        "xanchor": "left", "yanchor": "top",
        "bgcolor": "#343a40",
        "font": {"color": "#dee2e6"}
    }]
)

html = to_html(fig, include_plotlyjs=True, full_html=True)
with open("heatmap_general.html", "w", encoding="utf-8") as f:
    f.write(html)

