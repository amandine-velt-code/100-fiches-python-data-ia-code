import pandas as pd
from sklearn.ensemble import (
    HistGradientBoostingClassifier as HGB)
from sklearn.model_selection import (
    GroupKFold, cross_val_predict)

jours = pd.read_parquet("jours.parquet")
x = jours[["vib_e", "temp_e", "pres_e"]]  # écarts
appr = jours.jour < "2026-09-24"  # janv.-sept.
test = jours.jour >= "2026-10"  # oct.-déc.
modele = HGB(random_state=0)
ALERTE, PANNE = 500, 20_000  # coûts en euros

def bilan(proba, lignes, seuil):  # coût d'un seuil
    alerte = pd.Series(proba >= seuil, lignes.index)
    fausses = alerte[~lignes.y]
    annoncees = alerte[lignes.y].groupby(
        [lignes.machine, lignes.date]).any()
    cout = (ALERTE * fausses.sum()
            + PANNE * (~annoncees).sum())
    return cout, fausses, annoncees

# 1. Seuil au coût minimal, hors pli, par machine
proba_vc = cross_val_predict(
    modele, x[appr], jours.y[appr],
    cv=GroupKFold(5), groups=jours.machine[appr],
    method="predict_proba")[:, 1]
SEUILS = [k / 50 for k in range(1, 50)]
seuil = min(SEUILS, key=lambda s: bilan(
    proba_vc, jours[appr], s)[0])

# 2. Test (oct.-déc.) : jamais vu jusqu'ici
modele.fit(x[appr], jours.y[appr])
proba_test = modele.predict_proba(x[test])[:, 1]
cout, fausses, annoncees = bilan(
    proba_test, jours[test], seuil)
print(f"seuil {seuil} : pannes annoncées",
      f"{annoncees.sum()} / {len(annoncees)}")
print(f"fausses alertes : {fausses.sum()} jours")
print(f"coût : {cout} € ; sans modèle :",
      f"{PANNE * len(annoncees)} €")
