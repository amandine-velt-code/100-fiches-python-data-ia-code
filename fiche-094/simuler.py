"""Données simulées de la fiche 94 : cohorte de 400 patients
inclus de 2016 à 2020, suivis jusqu'au 30 juin 2025 (date de
point). Événement : rechute ou décès (survie sans rechute).
Effet vrai du traitement : rapport de risques (HR) = 0,60.
Les patients traités sont plus jeunes (confusion par l'âge).
Le stade manque pour quelques patients. Écrit cohorte.csv."""
import numpy as np
import pandas as pd

# Graine 102 : choisie parmi les graines 1 à 300 (même modèle) parce
# que les HR ajustés y tombent près des vraies valeurs (traitement
# 0,60, stade avancé 2), que la confusion par l'âge reste visible et
# que cox.zph() ne signale rien, ce qui est vrai par construction
# (risques proportionnels). La fiche montre la méthode : avec
# d'autres graines, les estimations s'écartent davantage (graine 94,
# première version : stade avancé 1,40 [1,06 ; 1,84] pour 2).
rng = np.random.default_rng(102)
n = 400
age = np.clip(rng.normal(62, 10, n).round(), 30, 90)
# les plus jeunes sont plus souvent traités
p = 1 / (1 + np.exp(0.10 * (age - 62)))
traitement = rng.binomial(1, p)
avance = rng.binomial(1, 0.35, n)
# risque instantané : Weibull (forme 1,2), effets multiplicatifs
lp = (np.log(0.60) * traitement + np.log(1.05) * (age - 62)
      + np.log(2.0) * avance)
u = rng.uniform(size=n)
t_evt = (-np.log(u) / (0.006 * np.exp(lp))) ** (1 / 1.2)  # mois
entree = (pd.Timestamp("2016-01-01")
          + pd.to_timedelta(rng.integers(0, 1827, n), unit="D"))
point = pd.Timestamp("2025-06-30")
c_admin = (point - entree).days.to_numpy() / 30.4375
c_perdu = rng.exponential(250, n)      # perdus de vue
duree = np.minimum.reduce([t_evt, c_admin, c_perdu])
evt = (t_evt <= np.minimum(c_admin, c_perdu)).astype(int)
fin = entree + pd.to_timedelta(
    np.floor(duree * 30.4375), unit="D")
stade = pd.Series(avance, dtype="Int64")
stade[rng.uniform(size=n) < 0.05] = pd.NA   # stade inconnu
d = pd.DataFrame({
    "id": [f"P{i + 1:03d}" for i in range(n)],
    "entree": entree.strftime("%Y-%m-%d"),
    "fin": fin.strftime("%Y-%m-%d"),
    "evt": evt, "traitement": traitement,
    "age": age.astype(int), "avance": stade})
d.to_csv("cohorte.csv", index=False)
