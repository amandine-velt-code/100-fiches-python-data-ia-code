"""Données brutes -> resultats/mesures.csv et
resultats/figure1.png (écrit avec un assistant IA,
relu et testé ; journal : fiche 89)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BRUTES = Path("donnees/brutes")
RES = Path("resultats")


def charger(dossier=BRUTES):
    """Toutes les campagnes, dans l'ordre des noms."""
    morceaux = []
    for f in sorted(dossier.glob("campagne_*.csv")):
        d = pd.read_csv(f)
        d["campagne"] = f.stem.removeprefix("campagne_")
        morceaux.append(d)
    d = pd.concat(morceaux, ignore_index=True)
    # plantule non germée : pas de longueur
    return d.dropna(subset=["longueur_mm"])


def figure(d, chemin):
    """Longueur par campagne et traitement."""
    fig, ax = plt.subplots(figsize=(5, 3))
    for k, (t, c) in enumerate([("temoin", "C0"),
                                ("sel", "C1")]):
        x = d[d.traitement == t]
        g = x.groupby("campagne").longueur_mm
        pos = range(g.ngroups)
        ax.plot([p + 0.15 * (2 * k - 1) for p in pos],
                g.mean(), "o", color=c, label=t)
    ax.set_xticks(range(g.ngroups), list(g.groups))
    ax.set_ylabel("longueur racinaire (mm)")
    ax.legend()
    fig.savefig(chemin, dpi=150)


if __name__ == "__main__":
    d = charger()
    d.to_csv(RES / "mesures.csv", index=False)
    figure(d, RES / "figure1.png")
