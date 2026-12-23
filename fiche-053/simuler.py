# Données fictives : 300 plants de vigne observés,
# malades (1) ou non (0). Quelques mesures manquent.
import numpy as np
import pandas as pd

rng = np.random.default_rng(37)
n = 300
cepage = rng.choice(["merlot", "syrah", "pinot"], n)
sol = rng.choice(["argile", "calcaire"], n)
humidite = rng.normal(70, 10, n).round(1)
temp = rng.normal(22, 3, n).round(1)
risque = (0.12 * (humidite - 70) + 0.3 * (temp - 22)
          + np.where(cepage == "pinot", 1.2, 0)
          + rng.normal(0, 1, n))
malade = (risque > 0.8).astype(int)
# 5 % des humidités manquent
humidite[rng.random(n) < 0.05] = np.nan
pd.DataFrame({"cepage": cepage, "sol": sol,
              "humidite": humidite, "temp": temp,
              "malade": malade}).to_csv("vigne.csv",
                                        index=False)
