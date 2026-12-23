"""Pic de mémoire de chaque façon de répondre à la question de
requete.py (juillet : moyenne et nombre de relevés par région).
Chaque variante tourne dans un processus neuf ; on mesure le pic
de mémoire résidente (ru_maxrss) au-delà de celui des imports.
Dans le dépôt du code du livre ; sa sortie est imprimée."""
import subprocess
import sys

ENTETE = """
import resource
import duckdb, pandas as pd, polars as pl
def pic():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
avant = pic()
"""
FIN = "\nprint(round((pic() - avant) * 1024 / 1e6))\n"
GROUPER = """
d = d[d["instant"].dt.month == 7]
r = d.groupby("region")["temp"].agg(moy="mean", n="count")
"""
VARIANTES = {
    "pandas, CSV entier": 'd = pd.read_csv("mesures.csv", '
                          'parse_dates=["instant"])' + GROUPER,
    "pandas, Parquet entier": 'd = pd.read_parquet("mesures.parquet")'
                              + GROUPER,
    "pandas, 3 colonnes": 'd = pd.read_parquet("mesures.parquet", '
                          'columns=["instant", "region", "temp"])'
                          + GROUPER,
    "pandas, colonnes + filtre": """
d = pd.read_parquet("mesures.parquet",
    columns=["instant", "region", "temp"],
    filters=[("instant", ">=", pd.Timestamp("2026-07-01")),
             ("instant", "<", pd.Timestamp("2026-08-01"))])
r = d.groupby("region")["temp"].agg(moy="mean", n="count")
""",
    "Polars, paresseux": """
r = (pl.scan_parquet("mesures.parquet")
     .filter(pl.col("instant").dt.month() == 7)
     .group_by("region")
     .agg(moy=pl.col("temp").mean(), n=pl.col("temp").count())
     .sort("region").collect())
""",
    "DuckDB, SQL": """
r = duckdb.sql(\"\"\"SELECT region, avg(temp) AS moy,
    count(temp) AS n FROM 'mesures.parquet'
    WHERE month(instant) = 7 GROUP BY region
    ORDER BY region\"\"\").df()
""",
}

for nom, code in VARIANTES.items():
    s = subprocess.run([sys.executable, "-I", "-c",
                        ENTETE + code + FIN],
                       capture_output=True, text=True, check=True)
    mo = int(s.stdout.split()[-1])
    print(f"{nom:26} {mo:4d}")
