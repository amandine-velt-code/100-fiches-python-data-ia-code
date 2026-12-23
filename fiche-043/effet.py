import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("essai.csv")        # fiche 42
h = df.groupby("traitement")["hauteur_cm"]
a, b = h.get_group("azote"), h.get_group("temoin")

# 1. Effet brut : différence des moyennes, en cm
diff = a.mean() - b.mean()
t = stats.ttest_ind(a, b, equal_var=False)  # Welch
ic = t.confidence_interval(0.95)  # IC de diff
print(f"différence {diff:.1f} cm,"
      f" IC à 95 % [{ic.low:.1f} ; {ic.high:.1f}]")
print(f"t = {t.statistic:.2f}, ddl = {t.df:.1f},"
      f" p = {t.pvalue:.4f}")

# 2. Effet standardisé : d de Cohen
na, nb = len(a), len(b)
# écart-type commun aux deux groupes
s = np.sqrt(((na - 1) * a.var()
             + (nb - 1) * b.var()) / (na + nb - 2))
d = diff / s
# g : d corrigé du biais des petits effectifs
g = d * (1 - 3 / (4 * (na + nb) - 9))  # Hedges
print(f"d de Cohen = {d:.2f},"
      f" g de Hedges = {g:.2f}")
