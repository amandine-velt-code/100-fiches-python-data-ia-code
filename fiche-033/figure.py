import matplotlib.pyplot as plt
import pandas as pd

large = pd.read_csv("large.csv", sep=";",
                    decimal=",")
g = large.groupby("variete")[["S1", "S2", "S3"]]
m = g.mean()            # 1 ligne par variété
e = g.std()["S3"]       # écart-type en S3

# Une figure, deux zones de tracé (Axes)
fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(4, 2.6), layout="constrained")

# A. Une courbe par variété
for var, style in [("Apache", "o-"),
                   ("Renan", "s--")]:
    ax1.plot([1, 2, 3], m.loc[var], style,
             label=var)
ax1.set(title="A. Croissance", xlabel="Semaine",
        ylabel="Hauteur moyenne (cm)",
        xticks=[1, 2, 3], ylim=(0, 50))
ax1.legend()
ax1.grid(alpha=0.3)

# B. Barres + barres d'erreur (écart-type)
ax2.bar(m.index, m["S3"], yerr=e, capsize=4,
        color=["#1f4e79", "#e0603f"])
ax2.set(title="B. Semaine 3", ylabel="Moyenne (cm)")

# Fichiers écrits dans le dossier courant
fig.savefig("figure.pdf")            # vectoriel
fig.savefig("figure.png", dpi=300)   # image
fig.savefig("figure.svg")            # web
plt.close(fig)
