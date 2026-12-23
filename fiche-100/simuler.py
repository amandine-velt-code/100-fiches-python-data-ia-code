"""Simule les mesures brutes de trois campagnes de la
thèse d'exemple (graine fixée) : longueur racinaire
de plantules, témoin ou sel (100 mM NaCl).
Écrit these/donnees/brutes/campagne_AAAA.csv.
Vrais effets : sel -9 mm ; campagnes 0, +3, -2 mm."""
from pathlib import Path

import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
dossier = Path(__file__).parent / "these" / "donnees" / "brutes"
dossier.mkdir(parents=True, exist_ok=True)
decalage = {"2024": 0.0, "2025": 3.0, "2026": -2.0}
for k, (annee, dec) in enumerate(decalage.items()):
    n = 24  # plantules par traitement
    trait = np.repeat(["temoin", "sel"], n)
    moy = 42.0 + dec - 9.0 * (trait == "sel")
    long_ = np.round(rng.normal(moy, 5.0), 1)
    # deux plantules non germées par campagne : vide
    manque = rng.choice(2 * n, size=2, replace=False)
    d = pd.DataFrame({
        "plante": [f"P{annee[2:]}-{i + 1:02d}"
                   for i in range(2 * n)],
        "traitement": trait,
        "longueur_mm": long_})
    d.loc[manque, "longueur_mm"] = np.nan
    d.to_csv(dossier / f"campagne_{annee}.csv", index=False)
