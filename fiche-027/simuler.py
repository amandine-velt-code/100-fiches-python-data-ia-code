"""Données de la fiche 27 : 60 plants, hauteur liée à l'azote.
Les plants peu fertilisés (azote < 50) ont plus souvent une hauteur
manquante (mécanisme « au hasard conditionnel », MAR). Écrit
complet.csv (la vérité, inconnue en vrai) et releves_azote.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(27)
n = 60
azote = rng.uniform(0, 120, n).round()
hauteur = (40 + 0.25 * azote + rng.normal(0, 6, n)).round(1)
complet = pd.DataFrame({"plante": [f"P{i:02d}" for i in range(1, n + 1)],
                        "azote": azote, "hauteur": hauteur})
complet.to_csv("complet.csv", index=False)
releves = complet.astype({"hauteur": object})
p = np.where(azote < 50, 0.6, 0.1)
manque = rng.random(n) < p
releves.loc[manque, "hauteur"] = ""
# deux codes « cachés » saisis à la main
idx = np.flatnonzero(manque)
releves.loc[idx[0], "hauteur"] = "nd"
releves.loc[idx[1], "hauteur"] = -999
releves.to_csv("releves_azote.csv", index=False)
print(manque.sum(), "hauteurs manquantes sur", n)
