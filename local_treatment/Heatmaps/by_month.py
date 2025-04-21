import pandas as pd
import plotly.graph_objects as go




df = pd.read_parquet("aggregated_by_hour_with_pct.parquet"))

# Metrics
metrics = [
    "Nombre de transactions",
    "Moyenne USD",
    "Moyenne Satoshi",
    "Satoshi total"
]

custom_colorscale = [
    [0.0, "#1e2d3a"],
    [0.01, "#472f7d"],
    [0.3,  "#a6366f"],
    [0.6,  "#f89441"],
    [1.0, "#f9d057"]
]

for annee in range(2009, 2022):
    for mois in range(1, 13):
        df_month = df[(df["Année"] == annee) & (df["Mois"] == mois)]
        if df_month.empty:
            continue

        traces = []
        labels = []

        for metric in metrics:
            for mode in ["valeurs", "%"]:
                col = metric if mode == "valeurs" else f"{metric} (%)"
                pivot = df_month.pivot(index="Jour", columns="Heure", values=col).reindex(index=range(1, 32), columns=range(0, 24))
                z_filled = pivot.fillna(0)

                if mode == "%":
                    z_max = z_filled.values.max() * 100
                    z_scaled = z_filled * 100  # change to %
                    colorbar_title = f"{metric} (%)"
                    zmin, zmax = 0, z_max
                else:
                    z_scaled = z_filled
                    colorbar_title = metric
                    zmin, zmax = 0, z_scaled.values.max()

                z_colors = [[val if val > 0 else -1 for val in row] for row in z_scaled.values]

                raw_col = metric
                raw_pivot = df_month.pivot(index="Jour", columns="Heure", values=raw_col).reindex(index=range(1, 32), columns=range(0, 24))
                pct_pivot = df_month.pivot(index="Jour", columns="Heure", values=f"{metric} (%)").reindex(index=range(1, 32), columns=range(0, 24))

                hover = [[
                    f"Jour: {y}<br>Heure: {x}h<br>{metric}: {raw_pivot.iloc[i][j]:,.0f}<br>Proportion: {pct_pivot.iloc[i][j]*100:.1f}%"
                    if z_colors[i][j] != -1 else
                    f"Jour: {y}<br>Heure: {x}h<br>Pas de données"
                    for j, x in enumerate(pivot.columns)]
                    for i, y in enumerate(pivot.index)]

                trace = go.Heatmap(
                    z=z_colors,
                    x=[str(h) for h in pivot.columns],
                    y=[str(d) for d in pivot.index],
                    colorscale=custom_colorscale,
                    zmin=zmin,
                    zmax=zmax,
                    colorbar=dict(title=colorbar_title),
                    hoverinfo="text",
                    hovertext=hover,
                    showscale=True
                )
                traces.append(trace)
                labels.append(f"{metric} ({mode})")

        fig = go.Figure(data=traces)
        for i in range(1, len(traces)):
            fig.data[i].visible = False

        dropdown_menu = [
            dict(
                label=labels[i],
                method="update",
                args=[{"visible": [j == i for j in range(len(traces))]}]
            ) for i in range(len(traces))
        ]

        fig.update_layout(
            
            xaxis_title="Heure",
            yaxis_title="Jour",
            plot_bgcolor="#212529",
            paper_bgcolor="#212529",
            font=dict(color="#dee2e6"),
            xaxis=dict(color="#dee2e6"),
            yaxis=dict(color="#dee2e6"),
            hoverlabel=dict(bgcolor="#2a2a2a", font_color="#dee2e6"),
            margin=dict(l=80, r=150, t=100, b=60),
            updatemenus=[
                dict(
                    buttons=dropdown_menu,
                    direction="down",
                    showactive=True,
                    x=0.01, y=1.15,
                    xanchor="left", yanchor="top",
                    bgcolor="#343a40",
                    font=dict(color="#dee2e6")
                )
            ]
        )

        output_file = f"heatmap_{annee}_{mois:02d}.html"
        fig.write_html(output_file)

print("ok")