"""Données simulées de la fiche 48 : consommation électrique
mensuelle d'un bâtiment (MWh), janvier 2017 à décembre 2024.
Tendance douce, saison annuelle (hiver haut) qui varie un peu
d'une année à l'autre, bruit autocorrélé (un mois fort suit
souvent un mois fort). Écrit conso.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(48)
mois = pd.date_range("2017-01-01", "2024-12-01", freq="MS")
n = len(mois)
t = np.arange(n)
tendance = 120 + 0.25 * t                    # + 3 MWh par an
saison = 18 * np.cos(2 * np.pi * (mois.month.to_numpy() - 1) / 12)
for i in range(12, n):                       # hivers variables
    saison[i] = saison[i - 12] + rng.normal(0, 1.5)
bruit = np.zeros(n)
for i in range(1, n):                        # AR(1)
    bruit[i] = 0.6 * bruit[i - 1] + rng.normal(0, 3)
conso = (tendance + saison + bruit).round(1)
pd.DataFrame({"mois": mois.strftime("%Y-%m"),
              "mwh": conso}).to_csv("conso.csv", index=False)
