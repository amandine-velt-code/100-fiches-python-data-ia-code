"""Données simulées de la fiche 34 : 40 plantes, 2 variétés x 2 azote."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(27)           # graine fixée
lignes = []
for var, base in [("Apache", 44.0), ("Renan", 40.0)]:
    for azote, gain in [("non", 0.0), ("oui", 5.0)]:
        h = rng.normal(base + gain, 3.0, size=10)
        for i, x in enumerate(h):
            lignes.append((var, azote, round(x, 1)))
df = pd.DataFrame(lignes, columns=["variete", "azote",
                                   "hauteur_cm"])
df["biomasse_g"] = (0.6 * df["hauteur_cm"]
                    + rng.normal(0, 2, len(df))).round(1)
df.to_csv("plantes.csv", index=False)
