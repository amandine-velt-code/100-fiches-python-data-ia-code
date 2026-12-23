import pandas as pd

df = pd.read_csv("releves.csv", sep=";",
                 decimal=",")

# Plusieurs résumés nommés, deux clés de groupe
res = df.groupby(["parcelle", "azote"]).agg(
    moyenne=("hauteur_cm", "mean"),
    n=("hauteur_cm", "count"),
)
print(res.round(1))

# transform : un résultat par ligne
g = df.groupby("variete")["hauteur_cm"]
df["ecart"] = df["hauteur_cm"] - g.transform("mean")
cols = ["plante", "variete", "ecart"]
print(df[cols].round(1).head(3))
