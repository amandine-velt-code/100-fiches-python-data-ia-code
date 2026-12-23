import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

# 1. Paradoxe de Simpson
df = pd.read_csv("parcelles_sols.csv")
brut = smf.ols("rendement ~ dose", data=df).fit()
# C() : le sol entre dans le modèle comme catégorie
aj = smf.ols("rendement ~ dose + C(sol)",
             data=df).fit()
print(f"pente sans le sol : {brut.params.dose:.2f}")
print(f"pente à sol égal  : {aj.params.dose:.2f}")

# 2. p-hacking : 10 000 essais SANS aucun effet,
# 5 variables mesurées, on garde la meilleure
rng = np.random.default_rng(35)
a = rng.normal(size=(10_000, 5, 20))  # 20 témoins
b = rng.normal(size=(10_000, 5, 20))  # 20 traités
# axis=2 : un test sur les 20 plantes, par variable
p = stats.ttest_ind(a, b, axis=2).pvalue
une = (p[:, 0] < 0.05).mean()         # 1re variable
best = (p.min(axis=1) < 0.05).mean()  # plus petit p
print(f"faux positifs, 1 variable : {une:.3f}")
print(f"faux positifs, meilleure / 5 : {best:.3f}")
