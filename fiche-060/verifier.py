"""Vérifie les chiffres cités dans le texte de la fiche 60 qui ne sont
pas dans la sortie imprimée. Lancer dans code/."""
import matplotlib

matplotlib.use("Agg")
import numpy as np
import pandas as pd
import shap
from sklearn.datasets import make_classification
from sklearn.ensemble import (HistGradientBoostingClassifier,
                              RandomForestClassifier,
                              RandomForestRegressor)
from sklearn.inspection import (PartialDependenceDisplay,
                                partial_dependence, permutation_importance)
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

d = pd.read_csv("parcelles_ble.csv")
X = d.drop(columns="rendement")
Xa, Xt, ya, yt = train_test_split(X, d["rendement"], test_size=0.25,
                                  random_state=0)
f = RandomForestRegressor(random_state=0).fit(Xa, ya)
noms = list(X.columns)

# Corrélation temp_air / temp_sol : 0,94
assert round(d.temp_air.corr(d.temp_sol), 2) == 0.94
# R² apprentissage 0,96 (test 0,74 dans la sortie) ; azote mélangé :
# R² test 0,74 - 1,000 = -0,26
assert round(f.score(Xa, ya), 2) == 0.96
pt = permutation_importance(f, Xt, yt, n_repeats=10, random_state=0)
assert round(f.score(Xt, yt) - pt.importances_mean[1], 2) == -0.26
# Régression linéaire (variables centrées réduites) : pluie 0,01,
# azote 0,89 ; R² test 0,62
lin = make_pipeline(StandardScaler(), LinearRegression()).fit(Xa, ya)
co = dict(zip(noms, lin[-1].coef_.round(2)))
assert co["pluie"] == 0.01 and co["azote"] == 0.89, co
assert round(lin.score(Xt, yt), 2) == 0.62
# Impureté, en part du total : id_parcelle 4,2 %, bio 2,7 %
mdi = dict(zip(noms, (100 * f.feature_importances_).round(1)))
assert mdi["id_parcelle"] == 4.2 and mdi["bio"] == 2.7, mdi
# Permutation sur l'apprentissage : id_parcelle 0,036 (0,004 sur test)
pa = permutation_importance(f, Xa, ya, n_repeats=10, random_state=0)
assert round(pa.importances_mean[0], 3) == 0.036
# Base SHAP 4,70 ; moyenne des rendements d'apprentissage 4,71
ex = shap.TreeExplainer(f)
assert round(float(ex.expected_value[0]), 2) == 4.70
assert round(ya.mean(), 2) == 4.71
# |SHAP| en part du total : temp_sol 7,5 %, bio 6,6 %
e = ex(Xt)
s = np.abs(e.values).mean(0)
part = dict(zip(noms, (100 * s / s.sum()).round(1)))
assert part["temp_sol"] == 7.5 and part["bio"] == 6.6, part
# Dépendance partielle de temp_sol (aucun effet simulé) : 4,95 -> 4,46
g = [11, 19]
dp = partial_dependence(f, Xt, ["temp_sol"], method="brute",
                        custom_values={"temp_sol": g})
assert list(dp["average"][0].round(2)) == [4.95, 4.46], dp["average"]
# Cloche de la pluie : centre moins bords 1,23 t/ha (simulé : 0,00008 x 150² = 1,8)
dp = partial_dependence(f, Xt, ["pluie"], method="brute",
                        custom_values={"pluie": [100, 250, 400]})
a = dp["average"][0]
assert round(a[1] - (a[0] + a[2]) / 2, 2) == 1.23, a
assert round(0.00008 * 150 ** 2, 1) == 1.8
# Sans temp_sol, R² test inchangé (0,75 contre 0,74) ;
# sans temp_air, temp_sol prend 0,23
sans = [c for c in noms if c != "temp_sol"]
f2 = RandomForestRegressor(random_state=0).fit(Xa[sans], ya)
assert round(f2.score(Xt[sans], yt), 2) == 0.75
# Sans temp_sol, l'importance de temp_air double : 0,125 -> 0,262
p2 = permutation_importance(f2, Xt[sans], yt, n_repeats=10, random_state=0)
assert round(p2.importances_mean[sans.index("temp_air")], 3) == 0.262
sans = [c for c in noms if c != "temp_air"]
f3 = RandomForestRegressor(random_state=0).fit(Xa[sans], ya)
p3 = permutation_importance(f3, Xt[sans], yt, n_repeats=10,
                            random_state=0)
assert round(p3.importances_mean[sans.index("temp_sol")], 2) == 0.23
# Graphe PDP + ICE en une ligne
PartialDependenceDisplay.from_estimator(f, Xt, ["pluie"], kind="both")
# Coalitions : 2^6 = 64, 2^100 ≈ 1,3 × 10^30
assert 2 ** 6 == 64 and f"{2 ** 100:.1e}" == "1.3e+30"
# Classification : HistGradientBoosting expliqué en log-cote
# (somme = decision_function) ; forêt : probabilité par classe
Xc, yc = make_classification(300, 5, random_state=0)
h = HistGradientBoostingClassifier(random_state=0).fit(Xc, yc)
eh = shap.TreeExplainer(h)(Xc[:20])
assert np.allclose(eh.base_values + eh.values.sum(1),
                   h.decision_function(Xc[:20]))
r = RandomForestClassifier(random_state=0).fit(Xc, yc)
er = shap.TreeExplainer(r)(Xc[:20])
assert er.values.shape == (20, 5, 2)
assert np.allclose(er.base_values + er.values.sum(1),
                   r.predict_proba(Xc[:20]))
print("verifier.py : chiffres du texte confirmés")
