"""Simule parcelles_ble.csv : rendement de blé (t/ha) de 1000 parcelles.
Vérité connue : azote (linéaire, +), pluie (en cloche, optimum 250 mm),
bio (binaire, -) et temp_air (-) agissent ; temp_sol, très corrélée à
temp_air, n'a aucun effet ; id_parcelle (identifiant numérique) non plus."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(60)
n = 1000
azote = rng.uniform(0, 200, n)
pluie = rng.uniform(100, 400, n)
temp_air = rng.normal(15, 2, n)
temp_sol = temp_air + rng.normal(0, 0.7, n)
bio = rng.binomial(1, 0.3, n)
id_parcelle = rng.permutation(n) + 1
rendement = (4 + 0.015 * azote
             - 0.00008 * (pluie - 250) ** 2
             - 0.25 * (temp_air - 15) - 0.6 * bio
             + rng.normal(0, 0.6, n))
pd.DataFrame({
    "id_parcelle": id_parcelle,
    "azote": azote.round(0), "pluie": pluie.round(0),
    "temp_air": temp_air.round(1), "temp_sol": temp_sol.round(1),
    "bio": bio, "rendement": rendement.round(2),
}).to_csv("parcelles_ble.csv", index=False)
