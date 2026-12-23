"""Lecture d'un Parquet à distance (non imprimé) :
Polars demande des morceaux du fichier (requêtes
HTTP « Range ») ; le serveur de fichiers de Python
ne les accepte pas : Polars refuse."""
import sys

import polars as pl

url = f"{sys.argv[1]}/eau/2026-01.parquet"
try:
    pl.scan_parquet(url).select(pl.len()).collect()
    print("lu")
except OSError as err:
    print("refusé :", "Range request not supported"
          in str(err))
