from os.path import getsize
from timeit import repeat

import pandas as pd

P = "mesures.parquet"
df = pd.read_csv("mesures.csv")
print(df.shape, df["instant"].dtype)
df["instant"] = pd.to_datetime(df["instant"])
df.to_parquet(P, compression="zstd")
df.to_parquet("par_region",  # un dossier
              partition_cols=["region"])
for f in ("mesures.csv", P):
    print(f, round(getsize(f) / 1e6, 1), "Mo")
print(pd.read_parquet(P)["instant"].dtype)
lire = {  # deux lectures chronométrées
    "CSV + dates": lambda: pd.read_csv(
        "mesures.csv", parse_dates=["instant"]),
    "Parquet": lambda: pd.read_parquet(P),
}
for nom, f in lire.items():  # meilleur de 3
    t = min(repeat(f, number=1, repeat=3))
    print(f"{nom:11} {1000 * t:4.0f} ms")
