"""Simule les données FICTIVES de la fiche (non imprimé) :
concentration d'un marqueur (pg/mL), 12 souris témoins et 12 traitées,
distributions log-normales (asymétriques), arrondies à 0,1.
  net    : graine 88, écart net (Mann-Whitney exact p = 0,0023)
  limite : graine 204, écart limite (Mann-Whitney exact p = 0,052)
Écrit donnees.csv (jeu, groupe, valeur)."""
import numpy as np
import pandas as pd

lignes = []
for jeu, graine, mu_t in (("net", 88, 3.6), ("limite", 204, 3.5)):
    g = np.random.default_rng(graine)
    tem = np.round(g.lognormal(3.0, 0.7, 12), 1)
    tra = np.round(g.lognormal(mu_t, 0.7, 12), 1)
    lignes += [(jeu, "témoin", v) for v in tem]
    lignes += [(jeu, "traité", v) for v in tra]
d = pd.DataFrame(lignes, columns=["jeu", "groupe", "valeur"])
d.to_csv("donnees.csv", index=False)
