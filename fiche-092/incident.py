"""Deux incidents (non imprimé) : une valeur de
mars corrigée à la main dans le lac, sans passer
par le catalogue ; une copie de juillet coupée en
plein milieu (fichier tronqué, non catalogué)."""
from pathlib import Path

import duckdb

mars = "lac/eau/2026-03.parquet"
duckdb.sql(f"""COPY (SELECT * REPLACE (CASE
  WHEN station = 'S05' AND instant =
  TIMESTAMP '2026-03-14 08:00:00' THEN 9.9
  ELSE ph END AS ph) FROM '{mars}')
  TO 'lac/tmp.parquet'""")
Path("lac/tmp.parquet").replace(mars)
complet = Path(mars).read_bytes()
Path("lac/eau/2026-07.parquet").write_bytes(
    complet[: len(complet) // 2])
