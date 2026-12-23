"""Vérifie les chiffres cités dans le texte de la fiche 96
(non imprimé). À lancer dans le dossier de visites.csv."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.stats.proportion as sp
from scipy.stats import chisquare
from statsmodels.stats.power import NormalIndPower

d = pd.read_csv("visites.csv")
assert len(d) == 38197 and d.id.nunique() == 30077
# taux par visite (piège « compter des visites ») : 7,8 et 8,7 %
pv = d.groupby("variante").conv.mean().mul(100).round(1)
assert list(pv) == [7.8, 8.7], pv
v = d.groupby("id").agg(variante=("variante", "first"),
                        canal=("canal", "first"),
                        conv=("conv", "max"))
t = v.groupby("variante").conv.agg(["size", "sum", "mean"])
# écart relatif : +12 %
assert round(100 * (t["mean"].B / t["mean"].A - 1)) == 12
# test z (groupé) et IC de Wald cohérents : l'IC exclut 0
z, p = sp.proportions_ztest(t["sum"][::-1], t["size"][::-1])
assert round(z, 2) == 3.41 and p < 0.001
# h de Cohen (fiche 50) : presque le même n
h = sp.proportion_effectsize(0.11, 0.10)
nh = NormalIndPower().solve_power(h, power=0.8, alpha=0.05)
assert 14740 < nh < 14751, nh
# SRM : 15 300 contre 14 700 donne p = 0,0005 (< 0,001)
assert round(chisquare([15300, 14700]).pvalue, 4) == 0.0005
# trafic prévu : 1 200 par variante en semaine, 750 le week-end
# 80 % de puissance atteints au jour 14, pas au jour 13
dj = np.arange(1, 22)
cum = np.where((dj - 1) % 7 >= 5, 750, 1200).cumsum()
pw = [sp.power_proportions_2indep(0.01, 0.10, x).power
      for x in cum]
assert pw[12] < 0.8 <= pw[13], pw[12:14]
assert cum[13] >= 14751 > cum[12]
# logistique : mêmes OR qu'en R (sortie_R.txt)
r = smf.logit("conv ~ variante + canal", v).fit(disp=0)
ors = np.exp(pd.concat([r.params, r.conf_int()], axis=1))
np.savetxt("or_py.txt", ors.iloc[1:].to_numpy(), fmt="%.8f")
assert list(ors.iloc[1].round(2)) == [1.14, 1.05, 1.22]
# peeking : 22 % (schéma) = 21,9 % arrondi
s = Path("sortie_peeking.txt").read_text()
assert "chaque jour 0.219" in s and "seuil 0.0500 : à J14 seul 0.050" in s
assert "chaque jour 0.019" in s
print("chiffres : ok")
