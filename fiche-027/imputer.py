import pandas as pd
from sklearn.impute import (IterativeImputer,
                            SimpleImputer)

# 1. Lire en déclarant les codes de « manquant »
#    (pandas lit déjà les cases vides comme NaN)
df = pd.read_csv("releves_azote.csv",
                 na_values=["nd", "-999"])
print(df.isna().sum().to_dict())
# part de manques si azote < 50 (True) ou non
peu = df["azote"] < 50
print(df["hauteur"].isna().groupby(peu)
        .mean().round(2).to_dict())

# 2. Cas complets : on supprime les lignes
cc = df.dropna()["hauteur"]

# 3. Médiane + colonne « était manquant »
X = df[["azote", "hauteur"]]
med = SimpleImputer(strategy="median",
                    add_indicator=True)
med.set_output(transform="pandas")  # DataFrame
m = med.fit_transform(X)
print(m.columns.tolist())

# 4. Itérative : prédit la hauteur par l'azote
it = IterativeImputer(random_state=0)
it.set_output(transform="pandas")
i = it.fit_transform(X)

vraie = pd.read_csv("complet.csv")["hauteur"]
versions = {"vraie": vraie, "cas complets": cc,
            "médiane": m["hauteur"],
            "itérative": i["hauteur"]}
for nom, h in versions.items():
    print(f"{nom:<12} moyenne {h.mean():.1f}"
          f"  écart-type {h.std():.1f}")
