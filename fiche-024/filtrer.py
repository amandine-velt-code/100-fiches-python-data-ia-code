import pandas as pd

df = pd.read_csv("releves.csv", sep=";",
                 decimal=",")

grands = df[df["hauteur_cm"] > 45]
print(grands[["plante", "hauteur_cm"]])

# Deux conditions : & (et), | (ou), parenthèses
masque = (df["variete"] == "Renan") & (
    df["azote"] == "oui")
print(df.loc[masque, "plante"].tolist())
print(df["hauteur_cm"].isna().sum(), "manquante")

tri = df.sort_values("hauteur_cm", ascending=False)
print(tri["plante"].head(3).tolist())
