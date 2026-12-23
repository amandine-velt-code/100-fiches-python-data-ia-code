import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingClassifier as HGB)
from sklearn.metrics import (
    average_precision_score as AP)
from sklearn.model_selection import (
    GroupKFold, KFold, cross_val_predict)
d = pd.read_parquet("jours.parquet")
N = ["vib", "temp", "pres"]             # niveaux
E = ["vib_e", "temp_e", "pres_e"]       # écarts
X = {"niveaux+écarts": d[N + E],
     "écarts seuls": d[E]}
a = d.jour < "2026-09-24"  # janv.-sept., marge 7 j
ya, m = d.y[a], HGB(random_state=0)
hasard = KFold(5, shuffle=True, random_state=0)
plis = [(hasard, None),                 # aléatoire
        (GroupKFold(5), d.machine[a])]  # machine
print("AP en VC (5 plis) aléatoire  machine")
for nom, x in X.items():
    ligne = f"{nom:18}"
    for cv, g in plis:
        p = cross_val_predict(
            m, x[a], ya, cv=cv, groups=g,
            method="predict_proba")[:, 1]
        ligne += f"{AP(ya, p):9.2f}"
    print(ligne)
