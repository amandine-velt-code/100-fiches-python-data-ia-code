import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

sns.set_theme(style="whitegrid",
              palette="colorblind")
df = pd.read_csv("plantes.csv")   # format long

# 1. Niveau figure : une facette par variété
g = sns.catplot(data=df, x="azote", y="hauteur_cm",
                col="variete", kind="box",
                height=2.6, aspect=0.9)
g.set_axis_labels("Azote", "Hauteur (cm)")
g.set_titles("{col_name}")   # titre = la variété
g.savefig("facettes.png", dpi=200)

# 2. Niveau axes : que montre la barre d'erreur ?
fig, (a1, a2) = plt.subplots(
    1, 2, figsize=(5, 2.6), sharey=True,
    layout="constrained")
sns.barplot(data=df, x="variete", y="hauteur_cm",
            errorbar=("ci", 95), seed=1, ax=a1)
sns.barplot(data=df, x="variete", y="hauteur_cm",
            errorbar="sd", ax=a2)
a1.set(title="IC à 95 % (défaut)",
       xlabel="Variété", ylabel="Hauteur (cm)")
a2.set(title="Écart-type", xlabel="Variété")
fig.savefig("barres.png", dpi=200)
