# Pseudonymiser un tableau avant envoi à une IA
import pandas as pd

# code_postal en texte : garde le 0 de 01000
df = pd.read_csv("participants.csv", sep=";",
                 dtype={"code_postal": str})

# 1. Supprimer ce qui ne sert pas à l'analyse
df = df.drop(columns=["email"])

# 2. Remplacer le nom par un code : P01, P02…
n = len(df)
df["code"] = [f"P{i:02d}" for i in range(1, n + 1)]
# Correspondance : à garder dans un autre dossier
cles = df[["code", "nom"]]
cles.to_csv("correspondance.csv", index=False)
df = df.drop(columns=["nom"])

# 3. Généraliser : année, département (faux
#    pour la Corse et l'outre-mer)
df["annee"] = df["naissance"].str[:4]
df["dept"] = df["code_postal"].str[:2]
df = df[["code", "annee", "dept", "score"]]
df.to_csv("participants_pseudo.csv", index=False)
print(df.to_string(index=False))

# 4. Seuil k : chaque groupe (même année, même
#    département) compte au moins k personnes
k = 5
groupes = df.groupby(["annee", "dept"])["code"]
taille = groupes.transform("size")
petits = df.loc[taille < k, "code"]
print(f"Sous k = {k} :", list(petits))
