"""Simule donnees/mesures.csv (graine fixée) : 3 stations,
60 jours de nitrates (mg/L). Non imprimé dans la fiche."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(91)
sortie = Path(sys.argv[1] if len(sys.argv) > 1 else "donnees")
sortie.mkdir(parents=True, exist_ok=True)
lignes = []
for station, moy in [("Amont", 9.0), ("Centre", 14.0), ("Aval", 21.0)]:
    for jour in pd.date_range("2026-10-01", periods=60, freq="D"):
        lignes.append((station, jour.date(), round(rng.normal(moy, 2.5), 1)))
df = pd.DataFrame(lignes, columns=["station", "date", "nitrates"])
df.to_csv(sortie / "mesures.csv", index=False)
