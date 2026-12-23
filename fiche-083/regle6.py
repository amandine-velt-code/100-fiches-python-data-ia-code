import pandas as pd

df = pd.read_csv("mesures.csv", sep=";",
                 decimal=",")

# Mêmes contrôles qu'en R : arrêt si l'un échoue
assert len(df) == 120, "pas 120 souris"
assert df["id"].is_unique, "souris en double"
poids = df["poids"].dropna()  # sans manquants
ok = poids.between(0, 60, inclusive="neither")
assert ok.all(), "poids hors de 0-60 g"

# 5 premiers poids (NA si l'un manque, comme R)
print(df["poids"].head(5).mean(skipna=False))
