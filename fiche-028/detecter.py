import pandas as pd
from scipy import stats
from sklearn.covariance import MinCovDet

souris = pd.read_csv("souris.csv", index_col="id")
foie = souris["foie_g"]
ids = foie.index

# 1. z classique : (x - moyenne) / écart-type
z = (foie - foie.mean()) / foie.std()

# 2. z robuste : médiane et MAD (× 1,4826)
mad = stats.median_abs_deviation(
    foie, scale="normal")
z_rob = (foie - foie.median()) / mad

scores = pd.DataFrame({"z": z, "z_rob": z_rob})
print(scores.loc[["S07", "S15", "S23"]].round(1))
print("z > 3       :", list(ids[z.abs() > 3]))
print("z_rob > 3,5 :", list(ids[z_rob.abs() > 3.5]))

# Cahier : S07 pèse 1310 mg. Erreur prouvée.
souris.loc["S07", "foie_g"] = 1310 / 1000

# 3. Deux variables : Mahalanobis robuste (MCD)
masses = souris[["masse_g", "foie_g"]]
mcd = MinCovDet(random_state=0).fit(masses)
d2 = pd.Series(mcd.mahalanobis(masses), ids)
seuil = stats.chi2.ppf(0.975, df=2)  # 7,38
alerte = d2[d2 > seuil].round(1)
print(alerte.to_frame("d2").T)  # distance au carré
