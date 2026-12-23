"""Données simulées de la fiche 96 : test A/B d'une nouvelle page
d'inscription d'une boutique en ligne, deux semaines pleines
(du lundi 2 au dimanche 15 novembre 2026). Chaque visiteur est
tiré au sort une fois pour toutes (A ou B, 50/50) et peut revenir
plusieurs fois : une ligne par visite. conv = 1 sur la visite où
il crée son compte ; montant = sa première commande (euros).
Taux de base selon le canal d'arrivée et le jour de la semaine.
Effet vrai de B : +1,0 point de conversion. Écrit visites.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(96)
jours = pd.date_range("2026-11-02", periods=14, freq="D")
we = jours.day_of_week >= 5                  # samedi, dimanche
n_jour = rng.poisson(np.where(we, 1500, 2400))
jour = np.repeat(np.arange(14), n_jour)    # 1re visite
n = len(jour)
canal = rng.choice(["pub", "recherche", "direct"], n,
                   p=[0.40, 0.35, 0.25])
base = pd.Series({"pub": 0.07, "recherche": 0.10,
                  "direct": 0.14})[canal].to_numpy()
base = base * np.where(we[jour], 1.10, 1.0)
b = rng.uniform(size=n) < 0.5              # variante B
conv = rng.uniform(size=n) < base + 0.010 * b
montant = np.where(conv, rng.lognormal(4.0, 0.6, n), 0)
# visites répétées : 1 + Poisson(0,35), 1 à 5 j d'écart
k = 1 + rng.poisson(0.35, n)
ids = np.repeat(np.arange(n), k)
rang = np.concatenate([np.arange(x) for x in k])
pas = rng.integers(1, 6, len(ids)) * (rang > 0)  # jours
j = jour[ids] + pd.Series(pas).groupby(ids).cumsum().to_numpy()
ids, j = ids[j <= 13], j[j <= 13]          # hors fenêtre
# la conversion a lieu à la dernière visite de la fenêtre
der = np.r_[ids[1:] != ids[:-1], True]
d = pd.DataFrame({
    "id": [f"V{i + 1:05d}" for i in ids],
    "jour": jours[j].strftime("%Y-%m-%d"),
    "variante": np.where(b[ids], "B", "A"),
    "canal": canal[ids],
    "conv": (conv[ids] & der).astype(int),
    "montant": np.where(der, montant[ids], 0).round(2)})
d.to_csv("visites.csv", index=False)
