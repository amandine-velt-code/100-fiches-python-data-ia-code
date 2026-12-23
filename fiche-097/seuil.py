import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingClassifier as HGB)
from sklearn.model_selection import (
    GroupKFold, cross_val_predict)
d = pd.read_parquet("jours.parquet")
x = d[["vib_e", "temp_e", "pres_e"]]  # écarts
a, t = d.jour < "2026-09-24", d.jour >= "2026-10"
m = HGB(random_state=0)
A, P = 500, 20_000  # fausse alerte, panne ratée
def bilan(proba, e, s):    # coût d'un seuil s
    al = pd.Series(proba >= s, index=e.index)
    fa = al[~e.y]              # fausses alertes
    vu = al[e.y].groupby([e.machine, e.date]).any()
    return A * fa.sum() + P * (~vu).sum(), fa, vu
pr = cross_val_predict(  # hors pli, par machine
    m, x[a], d.y[a], cv=GroupKFold(5),
    groups=d.machine[a],
    method="predict_proba")[:, 1]
s, cmin = None, None     # seuil au coût minimal
for k in range(1, 50):
    cout = bilan(pr, d[a], k / 50)[0]
    if cmin is None or cout < cmin:
        s, cmin = k / 50, cout
# test (oct.-déc.) : jamais vu jusqu'ici
pt = m.fit(x[a], d.y[a]).predict_proba(x[t])[:, 1]
cout, fa, vu = bilan(pt, d[t], s)
print(f"seuil {s} : pannes annoncées",
      f"{vu.sum()} / {len(vu)}")
print(f"fausses alertes : {fa.sum()} jours")
print(f"coût : {cout} € ; sans modèle :",
      f"{P * len(vu)} €")
