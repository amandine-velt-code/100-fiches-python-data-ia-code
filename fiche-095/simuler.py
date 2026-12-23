"""Données simulées de la fiche 95 : essai de quatre variétés de
blé (Ref, la variété de référence, puis V1, V2, V3) sur 6 sites,
en blocs complets aléatoires : 4 blocs par site, chaque variété
une fois par bloc, ordre tiré au sort (96 parcelles).
Effets vrais par rapport à Ref : V1 0, V2 +0,5, V3 +0,3 t/ha.
Écarts-types vrais : site 1,0 ; bloc 0,25 ; variété x site 0,3 ;
parcelle (résiduel) 0,4 t/ha. Deux pièges glissés : une parcelle
détruite (rendement manquant) et un rendement saisi en q/ha
(10 fois trop grand). Écrit essai_champ.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(95)
varietes = ["Ref", "V1", "V2", "V3"]
effet = {"Ref": 0.0, "V1": 0.0, "V2": 0.5, "V3": 0.3}
lignes = []
for s in range(1, 7):
    u_site = rng.normal(0, 1.0)
    u_vs = dict(zip(varietes, rng.normal(0, 0.3, 4)))
    for b in range(1, 5):
        u_bloc = rng.normal(0, 0.25)
        ordre = rng.permutation(varietes)   # tirage au sort
        for k, v in enumerate(ordre):
            y = (8.0 + u_site + u_bloc + effet[v] + u_vs[v]
                 + rng.normal(0, 0.4))
            lignes.append({"site": f"S{s}", "bloc": b,
                           "parcelle": f"S{s}-{4 * (b - 1) + k + 1:02d}",
                           "variete": v, "rendement": round(y, 2)})
d = pd.DataFrame(lignes)
# parcelle détruite (grêle) et saisie en q/ha au lieu de t/ha
d.loc[d.parcelle == "S5-10", "rendement"] = np.nan
i = d.parcelle == "S3-07"
d.loc[i, "rendement"] = (d.loc[i, "rendement"] * 10).round(1)
d.to_csv("essai_champ.csv", index=False)
