import pandas as pd

large = pd.read_csv("large.csv", sep=";",
                    decimal=",")

# Large -> long : une ligne par plante et semaine
long = large.melt(id_vars=["plante", "variete"],
                  value_vars=["S1", "S2", "S3"],
                  var_name="semaine",
                  value_name="hauteur_cm")

# "S2" -> 2 : la semaine devient un nombre
s = long["semaine"].str.removeprefix("S")
long["semaine"] = s.astype(int)
long = long.sort_values(["plante", "semaine"])
print(long.head(4))
print(len(large), "->", len(long), "lignes")

# Le format long se groupe directement
moy = long.groupby(["variete", "semaine"])
print(moy["hauteur_cm"].mean().unstack().round(1))
