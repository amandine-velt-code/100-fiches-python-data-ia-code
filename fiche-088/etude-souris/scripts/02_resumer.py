import pandas as pd

# Gain moyen par cage (l'unité expérimentale)
df = pd.read_csv("resultats/propres.csv")
par_cage = df.groupby(["cage", "groupe"])["gain"]
cages = par_cage.mean().round(2)
cages.to_csv("resultats/par_cage.csv")
print(cages)
