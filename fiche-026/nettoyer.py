import pandas as pd

df = pd.read_csv("brut.csv", sep=";", decimal=",",
                 na_values=["n.d."])
n0 = len(df)

# 1. Doublons exacts : on garde la 1re ligne
df = df.drop_duplicates()

# 2. Texte : espaces autour, majuscules
v = df["variete"].str.strip()
df["variete"] = v.str.capitalize()

# 3. Dates : deux formats connus, pas plus
txt = df["date"]
iso = pd.to_datetime(txt, format="%Y-%m-%d",
                     errors="coerce")
fr = pd.to_datetime(txt, format="%d/%m/%Y",
                    errors="coerce")
# trous de iso remplis par fr, ligne à ligne
df["date"] = iso.fillna(fr)
print(txt[df["date"].isna()])     # illisibles

# 4. Hauteurs hors de la plage plausible
# & = et, ~ = non ; between : 10 <= h <= 100
h = df["hauteur_cm"]
hors = h.notna() & ~h.between(10, 100)
print(df.loc[hors, ["plante", "hauteur_cm"]])

print(n0, "->", len(df), "lignes")
print(df["variete"].value_counts())

# Le brut reste intact : on écrit ailleurs
df.to_csv("propre.csv", sep=";", index=False)
