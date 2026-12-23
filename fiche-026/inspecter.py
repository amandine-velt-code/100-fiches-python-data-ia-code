import pandas as pd

# "n.d." (non disponible) devient un manquant
df = pd.read_csv("brut.csv", sep=";", decimal=",",
                 na_values=["n.d."])

print(df.dtypes)                  # types lus
print(df.isna().sum())            # manquants
print(df.duplicated().sum())      # doublons exacts
print(df["variete"].value_counts())
print(df["hauteur_cm"].describe().round(1))
