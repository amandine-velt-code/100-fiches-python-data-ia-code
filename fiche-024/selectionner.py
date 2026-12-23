import pandas as pd

df = pd.read_csv("releves.csv", sep=";",
                 decimal=",", index_col="plante")

print(df["hauteur_cm"].mean().round(1))  # colonne
print(df.loc["P03", "variete"])     # par étiquette
print(df.iloc[0:2, [1, 3]])         # par position
print(df.loc["P02":"P04", "hauteur_cm"])
