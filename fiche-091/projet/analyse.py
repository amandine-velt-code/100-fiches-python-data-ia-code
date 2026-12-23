"""Résume les mesures du dossier /donnees."""
import os
import platform
import sys
from pathlib import Path

import pandas as pd

# Dossier des données : /donnees par défaut
dossier = Path(os.getenv("DONNEES", "/donnees"))
fichier = dossier / "mesures.csv"
if not fichier.exists():
    sys.exit(f"Absent : {fichier} (-v oublié ?)")
print("Python", platform.python_version(),
      "| pandas", pd.__version__,
      "| uid", os.getuid())
df = pd.read_csv(fichier)
print(len(df), "mesures lues dans", fichier)
res = (df.groupby("station")["nitrates"]
         .agg(["count", "mean", "max"])
         .round(2))
print(res.to_string())
