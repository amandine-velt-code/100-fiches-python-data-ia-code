"""Données de la fiche 28 : 30 souris, masse corporelle et masse du
foie (g). Trois lignes particulières :
- S07 : foie saisi en milligrammes (1310 au lieu de 1,31) ;
- S15 : foie un peu lourd pour une souris légère (combinaison rare) ;
- S23 : souris obèse au foie gras, réelle et intéressante.
Écrit souris.csv."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(28)
n = 30
masse = rng.normal(25, 2.2, n).round(1)
foie = (0.05 * masse + rng.normal(0, 0.05, n)).round(2)
ids = [f"S{i:02d}" for i in range(1, n + 1)]
d = pd.DataFrame({"id": ids, "masse_g": masse, "foie_g": foie})
d.loc[6, "foie_g"] = 1310.0            # S07 : mg au lieu de g
d.loc[14, ["masse_g", "foie_g"]] = [21.8, 1.38]   # S15
d.loc[22, ["masse_g", "foie_g"]] = [34.6, 2.35]   # S23
d.to_csv("souris.csv", index=False)
