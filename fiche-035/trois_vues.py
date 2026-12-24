import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

df = pd.read_csv("lignees.csv")   # 2 lignées
print(df.groupby("lignee")["hauteur_cm"]
        .agg(["count", "mean", "std"]).round(1))

sns.set_theme(style="ticks", palette="colorblind")
fig, axs = plt.subplots(1, 3, figsize=(5, 2.6),
                        layout="constrained")
axs[2].sharey(axs[1])   # B et C : même échelle
opts = dict(data=df, x="lignee", y="hauteur_cm")

# A. Barres : moyenne et écart-type
sns.barplot(**opts, errorbar="sd", ax=axs[0])

# B. Boîte + chaque plante
sns.boxplot(**opts, fill=False, showfliers=False,
            ax=axs[1])
sns.stripplot(**opts, color="0.3", ax=axs[1])

# C. Chaque plante, moyenne et IC à 95 %
sns.stripplot(**opts, color="0.6", ax=axs[2])
sns.pointplot(**opts, errorbar=("ci", 95), seed=1,
              color="#e0603f", linestyle="none",
              ax=axs[2])

for ax, t in zip(axs, ["A. Barres", "B. Boîte",
                       "C. IC 95 %"]):
    ax.set(title=t, xlabel="",
           ylabel="Hauteur (cm)")
fig.savefig("trois_vues.png", dpi=200)
