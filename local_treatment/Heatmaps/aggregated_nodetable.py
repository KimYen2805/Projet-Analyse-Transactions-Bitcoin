import pandas as pd

# Lecture du fichier Parquet contenant les données journalières des nœuds
df = pd.read_parquet("aggregated_nodetable_daily.snappy.parquet")

# Extraction des informations de date : année, mois, jour
df["date"] = pd.to_datetime(df["date"])
df["Année"] = df["date"].dt.year
df["Mois"] = df["date"].dt.month
df["Jour"] = df["date"].dt.day

# Calcul du pourcentage du nombre de nœuds démarrés et terminés par jour,
# par rapport au total mensuel correspondant
df["started_count (%)"] = df["started_count"] / df.groupby(["Année", "Mois"])["started_count"].transform("sum") 
df["terminated_count (%)"] = df["terminated_count"] / df.groupby(["Année", "Mois"])["terminated_count"].transform("sum")
df["avg_balance_satoshi (%)"]= df["avg_balance_satoshi"]/ df.groupby(["Année", "Mois"])["avg_balance_satoshi"].transform("sum")

# Réorganisation des colonnes pour mettre les colonnes temporelles en premier
cols = ["date", "Année", "Mois", "Jour", "started_count", "terminated_count", "started_count (%)", "terminated_count (%)", "avg_balance_satoshi", "avg_balance_satoshi (%)"]
df = df[cols]

# Sauvegarde du nouveau fichier avec les colonnes normalisées en pourcentage
df.to_parquet("aggregated_nodetable_with_pct.parquet", index=False)

print("Fichier 'aggregated_nodetable_with_pct.parquet' généré avec les colonnes (%) normalisées par mois.")
