import numpy as np
import pandas as pd

# 30 plantes, deux mesures :
# l'une symétrique, l'autre asymétrique
rng = np.random.default_rng(29)      # graine fixée
df = pd.DataFrame({
    "hauteur_cm": rng.normal(40, 4, 30).round(1),
    "nitrate_mg_kg":
        rng.lognormal(3, 0.8, 30).round(1),
})
df.to_csv("mesures.csv", index=False)
