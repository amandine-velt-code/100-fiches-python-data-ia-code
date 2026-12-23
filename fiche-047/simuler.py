"""Données simulées de la fiche 47 : 24 plants (12 témoins,
12 avec engrais, codé 1) mesurés chaque semaine pendant 6 semaines.
Chaque plant a sa propre hauteur de départ et sa propre
vitesse de croissance. Écrit croissance.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(47)
lignes = []
for i in range(24):
    engrais = i >= 12
    depart = 10 + rng.normal(0, 2.5)        # propre au plant
    vitesse = 3 + 1.0 * engrais + rng.normal(0, 0.6)
    for s in range(6):
        h = depart + vitesse * s + rng.normal(0, 1.2)
        lignes.append({"plante": f"P{i + 1:02d}",
                       "engrais": int(engrais),
                       "semaine": s, "hauteur": round(h, 1)})
pd.DataFrame(lignes).to_csv("croissance.csv", index=False)
