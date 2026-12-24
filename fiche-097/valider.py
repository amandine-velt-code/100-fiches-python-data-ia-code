import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingClassifier as HGB)
from sklearn.metrics import (
    average_precision_score as AP)
from sklearn.model_selection import (
    GroupKFold, KFold, cross_val_predict)

jours = pd.read_parquet("jours.parquet")
NIVEAUX = ["vib", "temp", "pres"]
ECARTS = ["vib_e", "temp_e", "pres_e"]
VARIABLES = {
    "niveaux+écarts": jours[NIVEAUX + ECARTS],
    "écarts seuls": jours[ECARTS]}

# apprentissage : janv.-sept., 7 jours de marge
appr = jours.jour < "2026-09-24"
cible, modele = jours.y[appr], HGB(random_state=0)

# 5 plis : au hasard, ou par machine
hasard = KFold(5, shuffle=True, random_state=0)
DECOUPAGES = [(hasard, None),
              (GroupKFold(5), jours.machine[appr])]

print("AP en VC (5 plis) aléatoire  machine")
for nom, x in VARIABLES.items():
    ligne = f"{nom:18}"
    for plis, groupes in DECOUPAGES:
        proba = cross_val_predict(
            modele, x[appr], cible, cv=plis,
            groups=groupes,
            method="predict_proba")[:, 1]
        ligne += f"{AP(cible, proba):9.2f}"
    print(ligne)
