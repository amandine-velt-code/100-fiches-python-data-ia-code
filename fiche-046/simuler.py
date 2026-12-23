"""Données simulées de la fiche 46 (graine 46).
graines.csv : 240 graines, dose d'un traitement (0 à 4 g/L) et
température (15 ou 25 °C) ; germé = 1 ou 0.
pucerons.csv : 90 plants, variété A ou B, observés de 3 à 10
jours ; nombre de pucerons comptés (surdispersé)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(46)
n = 240
dose = rng.choice([0, 1, 2, 3, 4], n)
temp = rng.choice([15, 25], n)
lin = 1.2 - 0.6 * dose + 0.8 * (temp == 25)
germe = rng.binomial(1, 1 / (1 + np.exp(-lin)))
pd.DataFrame({"dose": dose, "temp": temp, "germe": germe}) \
    .to_csv("graines.csv", index=False)

m = 90
variete = np.repeat(["A", "B"], m // 2)
jours = rng.integers(3, 11, m)
taux = np.where(variete == "A", 2.0, 1.2)       # par jour
mu = taux * jours
k = 3.0                                          # surdispersion
nb = rng.negative_binomial(k, k / (k + mu))
pd.DataFrame({"variete": variete, "jours": jours, "pucerons": nb}) \
    .to_csv("pucerons.csv", index=False)
print(germe.mean().round(2), nb.mean().round(1), nb.var().round(1))
