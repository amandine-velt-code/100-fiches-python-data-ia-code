"""Vérifie les chiffres de la fiche 28 : texte, schéma et compléments
(script du dépôt du code du livre, non imprimé dans la fiche). Depuis code/ : python verifier.py"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats
from sklearn.ensemble import IsolationForest
from statsmodels.stats.outliers_influence import OLSInfluence

d = pd.read_csv("souris.csv", index_col="id")
x = d["foie_g"]
n = len(x)
# z maximal possible : (n - 1) / racine(n) (Shiffler, 1988)
z = (x - x.mean()) / x.std()
assert round(z.max(), 2) == round((n - 1) / n ** 0.5, 2) == 5.29
assert round(9 / 10 ** 0.5, 2) == 2.85
# bornes du z classique (schéma) et du z robuste
lo, hi = x.mean() - 3 * x.std(), x.mean() + 3 * x.std()
assert (round(lo), round(hi)) == (-672, 762)
mad = stats.median_abs_deviation(x, scale="normal")
assert (round(x.median() - 3.5 * mad, 2),
        round(x.median() + 3.5 * mad, 2)) == (0.68, 1.82)
# S07 corrigée : le z classique retrouve S23 (effet de masque)
d.loc["S07", "foie_g"] = 1.31
y = d["foie_g"]
z2 = (y - y.mean()) / y.std()
assert z2[z2.abs() > 3].index.tolist() == ["S23"]
assert round(z2["S23"], 1) == 4.5
# seuil du chi2 et fausses alertes attendues
assert round(stats.chi2.ppf(0.975, 2), 2) == 7.38
assert round(0.025 * n, 2) == 0.75
# Cook en Python = Cook en R ; seuils
f = sm.OLS(y, sm.add_constant(d["masse_g"])).fit()
inf = OLSInfluence(f)
cook = pd.Series(inf.cooks_distance[0], d.index)
assert cook.round(2)[["S15", "S19", "S23"]].tolist() == [
    0.35, 0.16, 5.98]
assert cook[cook > 4 / n].index.tolist() == ["S15", "S19", "S23"]
assert cook[cook > 1].index.tolist() == ["S23"]
h = pd.Series(inf.hat_matrix_diag, d.index)
# levier > 2p/n = 0,13 : S22 (sans influence) et S23
assert round(2 * 2 / n, 2) == 0.13
assert h[h > 4 / n].round(2).to_dict() == {"S22": 0.14, "S23": 0.40}
assert cook["S22"] < 0.1
# IC à 95 % de la pente avec et sans S23
ic = f.conf_int().loc["masse_g"].round(3).tolist()
assert ic == [0.053, 0.086]
g = sm.OLS(y.drop("S23"),
           sm.add_constant(d["masse_g"].drop("S23"))).fit()
assert g.conf_int().loc["masse_g"].round(3).tolist() == [0.030, 0.055]
# Huber (M, réglage par défaut de rlm) : 0,052
hub = sm.RLM(y, sm.add_constant(d["masse_g"]),
             M=sm.robust.norms.HuberT()).fit()
assert round(hub.params["masse_g"], 3) == 0.052
w = pd.Series(hub.weights, d.index).round(2)
assert w[["S15", "S23"]].tolist() == [0.27, 0.13]
# IsolationForest : 5 ou 6 souris signalées selon la graine
X = d[["masse_g", "foie_g"]]
nb = {(IsolationForest(random_state=s).fit_predict(X) == -1).sum()
      for s in range(4)}
assert nb == {5, 6}, nb
print("chiffres du texte : conformes")
