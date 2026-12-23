# Données fictives : 45 parcelles, 3 types de sol.
# Plus le sol est pauvre, plus on y met d'engrais.
import numpy as np
import pandas as pd

rng = np.random.default_rng(35)
# rendement de base et dose moyenne par sol
sols = {"pauvre": (20, 11), "moyen": (35, 7),
        "riche": (50, 3)}
lignes = []
for sol, (base, dose_moy) in sols.items():
    dose = rng.normal(dose_moy, 1.5, 15).round(1)
    rdt = base + 0.8 * dose + rng.normal(0, 2, 15)
    lignes += [(sol, d, round(r, 1))
               for d, r in zip(dose, rdt)]
df = pd.DataFrame(
    lignes, columns=["sol", "dose", "rendement"])
df.to_csv("parcelles_sols.csv", index=False)
