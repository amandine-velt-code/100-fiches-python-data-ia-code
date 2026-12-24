from os.path import getsize

import pandas as pd

PARQUET = "mesures.parquet"

# 1. Lire le CSV : la date reste du texte
df = pd.read_csv("mesures.csv")
print(df.shape, df["instant"].dtype)

# 2. Écrire en Parquet, puis en partitions
df["instant"] = pd.to_datetime(df["instant"])
df.to_parquet(PARQUET, compression="zstd")
df.to_parquet("par_region",  # un dossier
              partition_cols=["region"])

# 3. Comparer tailles et types
for fichier in ("mesures.csv", PARQUET):
    taille = round(getsize(fichier) / 1e6, 1)
    print(fichier, taille, "Mo")
print(pd.read_parquet(PARQUET)["instant"].dtype)
