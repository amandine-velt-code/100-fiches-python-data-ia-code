import pandas as pd

large = pd.read_csv("large.csv", sep=";",
                    decimal=",")
long = large.melt(id_vars=["plante", "variete"],
                  var_name="semaine",
                  value_name="hauteur_cm")

# Long -> large : une colonne par semaine
w = long.pivot(index="plante", columns="semaine",
               values="hauteur_cm")
print(w)

# P01 mesurée deux fois en S1 : pivot refuse
# (copie de la 1re ligne, autre hauteur)
autre = long.head(1).assign(hauteur_cm=14.1)
double = pd.concat([long, autre])
try:
    double.pivot(index="plante", columns="semaine",
                 values="hauteur_cm")
except ValueError as e:
    print(e)          # message de la ValueError

# pivot_table résume : moyenne de 12.1 et 14.1
t = double.pivot_table(index="plante",
                       columns="semaine",
                       values="hauteur_cm",
                       aggfunc="mean")
print(t.loc["P01"])
