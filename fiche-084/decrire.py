import pandas as pd

# -99 = « non mesuré » : manquant dès la lecture
df = pd.read_csv("souris.csv", na_values=[-99])

# Type de chaque colonne et nombre de valeurs
df.info()

# Nombre de manquants par colonne
print(df.isna().sum())

# Groupes équilibrés ? crosstab = tableau croisé
print(pd.crosstab(df["groupe"], df["sexe"]))

# Cages distinctes par groupe (unité, § 2)
print(df.groupby("groupe")["cage"].nunique())

# Valeurs plausibles ? min, max, moyenne...
print(df["poids_j28"].describe())
