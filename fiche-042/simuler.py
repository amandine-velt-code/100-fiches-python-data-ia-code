import numpy as np
import pandas as pd

# 24 plantes : 12 témoins, 12 avec azote
rng = np.random.default_rng(30)      # graine fixée
n = 12
df = pd.DataFrame({
    "traitement": ["temoin"] * n + ["azote"] * n,
    "hauteur_cm": np.r_[
        rng.normal(38, 4, n),        # témoins
        rng.normal(43, 4, n)].round(1),  # azote
    "fleurie": np.r_[rng.random(n) < 0.25,
                     rng.random(n) < 0.75],
})
df["fleurie"] = df["fleurie"].map({True: "oui",
                                   False: "non"})
df.to_csv("essai.csv", index=False)
