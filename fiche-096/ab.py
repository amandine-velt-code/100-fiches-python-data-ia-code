import duckdb
import numpy as np
import statsmodels.stats.proportion as sp
from scipy.stats import chisquare

# étape 2 : n/variante, 10 -> 11 %, bilatéral
n = sp.samplesize_proportions_2indep_onetail(
    diff=0.01, prop2=0.10, power=0.8)
print(f"n prévu par variante : {np.ceil(n):.0f}")
# étape 7 : une ligne par VISITEUR, en SQL
v = duckdb.sql("""SELECT id, max(conv) AS conv,
  any_value(variante) AS variante,
  count(DISTINCT variante) AS nb
  FROM 'visites.csv' GROUP BY id""").df()
assert (v.nb == 1).all()  # aucun cookie en A et B
t = v.groupby("variante").conv.agg(
    ["size", "sum", "mean"])
print(t.round(4))
# étape 3 : ratio 50/50 respecté ? (SRM)
srm = chisquare(t["size"]).pvalue
print(f"SRM : p = {srm:.2f}")
# étape 4 : B - A, IC à 95 % et test z
k, m = t["sum"], t["size"]
ic = sp.confint_proportions_2indep(
    k.B, m.B, k.A, m.A, method="wald")
d = 100 * np.r_[t["mean"].B - t["mean"].A, ic]
z, p = sp.proportions_ztest(k[::-1], m[::-1])
print("B - A et IC (points) :",
      *[f"{x:.2f}" for x in d], f"; p = {p:.4f}")
