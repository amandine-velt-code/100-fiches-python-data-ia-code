import pandas as pd
from scipy import stats
from sklearn.covariance import MinCovDet
d = pd.read_csv("souris.csv", index_col="id")
x = d["foie_g"]
ids = x.index
# 1. Tukey : hors de [Q1 - 1,5 IQR ; Q3 + 1,5 IQR]
q1, q3 = x.quantile([0.25, 0.75])
e = 1.5 * (q3 - q1)
tukey = (x < q1 - e) | (x > q3 + e)
# 2. z classique : (x - moyenne) / écart-type
z = (x - x.mean()) / x.std()
# 3. z robuste : médiane et MAD (× 1,4826)
mad = stats.median_abs_deviation(x, scale="normal")
zr = (x - x.median()) / mad
t = pd.DataFrame({"z": z, "z_robuste": zr})
print(t.loc[["S07", "S15", "S23"]].round(1))
print("Tukey    :", ids[tukey].tolist())
print("z > 3    :", ids[z.abs() > 3].tolist())
print("zr > 3,5 :", ids[zr.abs() > 3.5].tolist())
# Cahier : S07 pèse 1310 mg. Erreur prouvée.
d.loc["S07", "foie_g"] = 1310 / 1000
# 4. Deux variables : Mahalanobis robuste (MCD)
X = d[["masse_g", "foie_g"]]
mcd = MinCovDet(random_state=0).fit(X)
d2 = pd.Series(mcd.mahalanobis(X), X.index)
seuil = stats.chi2.ppf(0.975, df=2)  # 7,38
alerte = d2[d2 > seuil].round(1)
print(alerte.to_frame("d2").T)  # d2 > 7,38
