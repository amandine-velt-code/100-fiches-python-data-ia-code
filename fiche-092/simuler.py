"""Simule six livraisons mensuelles d'un réseau de suivi de
la qualité de l'eau : 12 stations, une mesure par heure, de
janvier à juin 2026. Écrit livraisons/2026-01.csv, etc.
et la même table dans eau.db (non imprimé)."""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(92)
heures = pd.date_range("2026-01-01", "2026-06-30 23:00", freq="h")
stations = [f"S{i:02d}" for i in range(1, 13)]
base = dict(zip(stations, rng.uniform(8, 40, len(stations))))
morceaux = []
for s in stations:
    n = len(heures)
    morceaux.append(pd.DataFrame({
        "station": s,
        "instant": heures,
        "nitrates_mg_l": np.round(
            base[s] + rng.normal(0, 3, n), 1).clip(0),
        "ph": np.round(7.4 + rng.normal(0, 0.2, n), 2),
    }))
df = pd.concat(morceaux).sort_values(["instant", "station"])
dossier = Path("livraisons")
dossier.mkdir(exist_ok=True)
for mois, bloc in df.groupby(df["instant"].dt.strftime("%Y-%m")):
    bloc.to_csv(dossier / f"{mois}.csv", index=False)
# la même table dans une base SQLite (pour base.py)
Path("eau.db").unlink(missing_ok=True)
with sqlite3.connect("eau.db") as con:
    df.to_sql("mesures", con, index=False)
con.close()
