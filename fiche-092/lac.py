"""Range les livraisons dans le lac (Parquet)."""
import hashlib
import json
from pathlib import Path

import duckdb

CAT = Path("lac/catalogue.json")
cat = {"licence": "CC-BY-4.0", "fichiers": []}
if CAT.exists():
    cat = json.loads(CAT.read_text("utf-8"))
vus = {e["source"] for e in cat["fichiers"]}
Path("lac/eau").mkdir(parents=True, exist_ok=True)
for csv in sorted(Path("livraisons").glob("*.csv")):
    if csv.name in vus:
        continue  # déjà là : pas de doublon
    pq = f"eau/{csv.stem}.parquet"
    duckdb.sql(f"COPY (FROM '{csv}') TO 'lac/{pq}'")
    with open(f"lac/{pq}", "rb") as f:
        h = hashlib.file_digest(f, "sha256")
    n = len(cat["fichiers"]) + 1  # version n
    cat["fichiers"].append({"version": n,
        "fichier": pq, "source": csv.name,
        "sha256": h.hexdigest()})
# écrire à côté puis renommer : jamais à demi
tmp = CAT.with_suffix(".tmp")
tmp.write_text(json.dumps(cat, indent=1), "utf-8")
tmp.replace(CAT)
