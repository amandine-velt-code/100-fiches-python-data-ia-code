import pandas as pd

df = pd.read_csv("releves.csv", sep=";",
                 decimal=",")
par = pd.read_csv("parcelles.csv", sep=";")

m = pd.merge(df, par, on="parcelle", how="left",
             validate="many_to_one", indicator=True)
print(m["_merge"].value_counts())
sans = m["_merge"] == "left_only"
print(m.loc[sans, ["plante", "parcelle", "sol"]])

# Tableau croisé : variété × azote
t = df.pivot_table(index="variete",
                   columns="azote",
                   values="hauteur_cm",
                   aggfunc="mean")
print(t.round(1))

