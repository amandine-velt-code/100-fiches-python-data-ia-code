"""Données des fiches 36 à 40 (restituer) : une plateforme de
séquençage reçoit des échantillons de quatre équipes, de janvier à
novembre 2026. Pour chacun : date de réception, date de rendu (vide
s'il est encore en cours), équipe, résultat (ok / échec).
Écrit echantillons.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(36)
jours = pd.date_range("2026-01-05", "2026-11-30", freq="D")
jours = jours[jours.day_of_week < 5]           # jours ouvrés
lignes = []
equipes = ["Génomique", "Microbio", "Plantes", "Neuro"]
poids = [0.35, 0.25, 0.25, 0.15]
for j in jours:
    n = rng.poisson(6 + 3 * (j.month in (3, 4, 10, 11)))
    for _ in range(n):
        eq = rng.choice(equipes, p=poids)
        delai = rng.gamma(4, 2.2 + 1.3 * (j.month >= 10))
        rendu = j + pd.Timedelta(days=float(np.ceil(delai)))
        echec = rng.random() < (0.03 + 0.05 * (eq == "Plantes"))
        lignes.append((j.date(), rendu.date(), eq,
                       "échec" if echec else "ok"))
d = pd.DataFrame(lignes, columns=["recu", "rendu", "equipe",
                                  "resultat"])
fin = pd.Timestamp("2026-11-30").date()
d.loc[d["rendu"] > fin, ["rendu", "resultat"]] = None
d.insert(0, "id", [f"E{i:05d}" for i in range(1, len(d) + 1)])
d.to_csv("echantillons.csv", index=False)
print(len(d), "échantillons,", d["rendu"].isna().sum(), "en cours")
