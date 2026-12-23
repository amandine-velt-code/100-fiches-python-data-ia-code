import numpy as np
import pandas as pd

# 30 plantes : azote du sol et biomasse sèche
rng = np.random.default_rng(32)      # graine fixée
azote = rng.uniform(5, 60, 30)       # mg/kg
bruit = rng.normal(0, 0.35, 30)      # g
biomasse = 1.5 + 0.04 * azote + bruit
pd.DataFrame({
    "azote_mg_kg": azote.round(1),
    "biomasse_g": biomasse.round(2),
}).to_csv("sol.csv", index=False)
