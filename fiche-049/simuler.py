import numpy as np
import pandas as pd
from scipy import stats

# 1 000 gènes, 8 témoins contre 8 traités ;
# seuls les 100 premiers changent vraiment
rng = np.random.default_rng(33)      # graine fixée
temoin = rng.normal(0, 1, (1000, 8))
traite = rng.normal(0, 1, (1000, 8))
traite[:100] += 2                    # vrai effet
t = stats.ttest_ind(traite, temoin, axis=1,
                    equal_var=False)  # 1 000 tests
pd.DataFrame({
    "gene": [f"g{i:04d}" for i in range(1000)],
    "p": t.pvalue,
    "vrai_effet": np.where(np.arange(1000) < 100,
                           "TRUE", "FALSE"),
}).to_csv("pvaleurs.csv", index=False)
