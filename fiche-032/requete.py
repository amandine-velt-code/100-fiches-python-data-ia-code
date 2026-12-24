import duckdb
import polars as pl
from polars.testing import assert_frame_equal

PARQUET = "mesures.parquet"

# 1. Polars : un plan paresseux (rien n'est lu)
plan = (pl.scan_parquet(PARQUET)
        .filter(pl.col("instant").dt.month() == 7)
        .group_by("region")
        .agg(moy=pl.col("temp").mean(),
             n=pl.col("temp").count())
        .sort("region"))
par_polars = plan.collect()  # lecture et calcul

# 2. DuckDB : la même question en SQL
sql = f"""SELECT region, avg(temp) AS moy,
  count(temp) AS n FROM '{PARQUET}'
  WHERE month(instant) = 7
  GROUP BY region ORDER BY region"""
par_duckdb = duckdb.sql(sql).pl()  # en Polars

# 3. Mêmes résultats ? Sinon, erreur.
assert_frame_equal(par_polars, par_duckdb,
                   check_dtypes=False)
tableau = par_polars.to_pandas().round(2)
print(tableau.to_string(index=False))

# 4. Fin du plan : ce que lit Polars
for ligne in plan.explain().splitlines()[-4:-1]:
    print(ligne.strip())
