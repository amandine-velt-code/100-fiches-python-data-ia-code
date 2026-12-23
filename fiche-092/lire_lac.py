"""Lit le lac par son catalogue."""
import hashlib
import json

import duckdb

with open("lac/catalogue.json", "rb") as f:
    cat = json.load(f)
for e in cat["fichiers"]:  # contrôle d'intégrité
    with open("lac/" + e["fichier"], "rb") as f:
        h = hashlib.file_digest(f, "sha256")
    if h.hexdigest() != e["sha256"]:
        print("modifié :", e["fichier"])
try:  # tout le dossier, par joker
    duckdb.sql("FROM 'lac/eau/*.parquet'").shape
except duckdb.Error as err:
    print("joker :", str(err).split(" at")[0])
for v in (3, 6):  # la table à la version v
    liste = [f"lac/{e['fichier']}" for e in
             cat["fichiers"] if e["version"] <= v]
    r = duckdb.execute("""SELECT count(*),
      round(avg(nitrates_mg_l), 2)
      FROM read_parquet(?)""", [liste]).fetchall()
    print(f"version {v} :", r[0])
