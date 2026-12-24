"""Vérifie les chiffres cités dans le texte de la fiche 97.
Relance variables.py, valider.py et seuil.py (dans le dossier des
données) et recalcule ce qui manque."""
import contextlib
import io
import runpy

import pandas as pd

with contextlib.redirect_stdout(io.StringIO()):
    gv = runpy.run_path("variables.py")
    gx = runpy.run_path("valider.py")
    g = runpy.run_path("seuil.py")
d, a, t = g["jours"], g["appr"], g["test"]
s, vu = g["seuil"], g["annoncees"]
bilan, pr = g["bilan"], g["proba_vc"]
c = pd.read_csv("capteurs.csv.gz")
v = pd.read_csv("verite.csv", parse_dates=["date"])
# bandeau : 24 machines, 3 relevés par jour, 69 pannes dont 57 avec signe
assert c.machine.nunique() == 24 and len(v) == 69
assert c.instant.str[11:].isin(["00:00:00", "08:00:00",
                                "16:00:00"]).all()
assert v.signe.sum() == 57, v.signe.sum()
# page 1 : 5,7 % de jours positifs ; « jamais de panne » : 94 %
ya = d.y[a]
assert round(ya.mean(), 3) == 0.057
assert round(1 - ya.mean(), 2) == 0.94
# page 2 : 2 des 5 pannes ratées n'avaient aucun signe
rate = vu[~vu].index
sig = v.set_index(["machine", "date"]).loc[rate, "signe"]
assert len(rate) == 5 and (sig == 0).sum() == 2, sig
assert s == 0.16
# coût des plis : varie peu entre 0,10 et 0,36 (moins de 11 %)
cs = {k / 50: bilan(pr, d[a], k / 50)[0] for k in range(5, 19)}
assert min(cs.values()) == cs[0.16]
assert max(cs.values()) / min(cs.values()) < 1.11, cs
# 180 000 € contre 340 000 € : « presque divisé par deux »
assert 0.5 < 180000 / 340000 < 0.55
# délai d'annonce : 4 pannes seulement annoncées 6 à 7 jours avant
dt, pt = d[t], g["proba_test"]
al = dt[pt >= s]
prem = al[al.y].groupby(["machine", "date"]).jour.min()
delai = (prem.index.get_level_values("date") - prem).dt.days
assert len(delai) == 12 and (delai >= 6).sum() == 4, delai
# test avec niveaux : AP 0,23
from sklearn.metrics import average_precision_score as AP
xn = gx["VARIABLES"]["niveaux+écarts"]
m = g["modele"].fit(xn[a], d.y[a])
assert round(AP(d.y[t], m.predict_proba(xn[t])[:, 1]), 2) == 0.23
# test (octobre à décembre) : AP 0,24, précision 0,21, rappel 0,37
yt, al = d.y[t], pt >= s
assert round(AP(yt, pt), 2) == 0.24
assert round(yt[al].mean(), 2) == 0.21
assert round(al[yt].mean(), 2) == 0.37
assert len(d) == 8688
# fausses alertes : 64 jours sur 160 pour M05 (capteur qui dérive)
f = g["fausses"].groupby(d.machine).sum()
assert f.idxmax() == "M05" and f.max() == 64 and f.sum() == 160
print("chiffres du texte : conformes")
