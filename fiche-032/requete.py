from timeit import repeat

import duckdb
import pandas as pd
import polars as pl

F = "mesures.parquet"

def avec_pandas():  # 3 colonnes, sans filters=
    d = pd.read_parquet(
        F, columns=["instant", "region", "temp"])
    d = d[d["instant"].dt.month == 7]
    return (d.groupby("region", as_index=False)
            ["temp"].agg(moy="mean", n="count"))

plan = (pl.scan_parquet(F)  # rien n'est lu
        .filter(pl.col("instant").dt.month() == 7)
        .group_by("region")
        .agg(moy=pl.col("temp").mean(),
             n=pl.col("temp").count())
        .sort("region"))
sql = f"""SELECT region, avg(temp) AS moy,
  count(temp) AS n FROM '{F}'
  WHERE month(instant) = 7
  GROUP BY region ORDER BY region"""
outils = {  # nom -> fonction, appelée plus bas
    "pandas": avec_pandas,
    "Polars": lambda: plan.collect().to_pandas(),
    "DuckDB": lambda: duckdb.sql(sql).df(),
}
res = {nom: f() for nom, f in outils.items()}
for nom in ("Polars", "DuckDB"):
    pd.testing.assert_frame_equal(  # erreur si ≠
        res["pandas"], res[nom], check_dtype=False)
print(res["pandas"].round(2).to_string(index=False))
for nom, f in outils.items():  # meilleur de 3
    t = min(repeat(f, number=1, repeat=3))
    print(f"{nom:7} {1000 * t:4.0f} ms")
for ligne in plan.explain().splitlines()[-4:-1]:
    print(ligne.strip())  # fin du plan : lecture
