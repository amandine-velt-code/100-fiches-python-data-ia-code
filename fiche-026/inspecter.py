import pandas as pd

# "n.d." (non disponible) devient un manquant
df = pd.read_csv("brut.csv", sep=";", decimal=",",
                 na_values=["n.d."])

# end="\n\n" : une ligne vide après le résultat
print(df.dtypes, end="\n\n")          # types lus
print(df.isna().sum(), end="\n\n")    # manquants
print("Doublons", df.duplicated().sum(), end="\n\n")
print(df["variete"].value_counts(), end="\n\n")
print(df["hauteur_cm"].describe().round(1))
