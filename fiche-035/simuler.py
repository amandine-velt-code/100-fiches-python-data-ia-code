"""Données de la fiche 35 : deux lignées de 12 plantes, de même
moyenne mais de formes différentes (L1 en cloche, L2 en deux
paquets). Graine fixée : chaque exécution donne les mêmes valeurs.
Écrit lignees.csv dans le dossier courant."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(28)      # graine
a = rng.normal(40, 4, 12)            # en cloche
b = np.r_[rng.normal(34, 1.5, 6),    # deux
          rng.normal(46, 1.5, 6)]    # paquets
b = b - b.mean() + a.mean()          # même moyenne
df = pd.DataFrame({
    "lignee": ["L1"] * 12 + ["L2"] * 12,
    "hauteur_cm": np.r_[a, b].round(1)})
df.to_csv("lignees.csv", index=False)
