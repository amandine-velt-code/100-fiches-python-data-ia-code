import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

df = pd.read_csv("sol.csv")          # 30 plantes
x, y = df["azote_mg_kg"], df["biomasse_g"]

# 1. Corrélation : force du lien
r = stats.pearsonr(x, y)             # linéaire
rho = stats.spearmanr(x, y)          # rangs
print(f"Pearson r = {r.statistic:.2f},"
      f" p = {r.pvalue:.1e}")
print(f"Spearman rho = {rho.statistic:.2f}")

# 2. Régression : y = a + b * x + erreur
m = smf.ols("biomasse_g ~ azote_mg_kg",
            data=df).fit()   # moindres carrés
a, b = m.params                   # ordonnée, pente
lo, hi = m.conf_int().loc["azote_mg_kg"]
print(f"ordonnée a = {a:.2f} g,"
      f" pente b = {b:.4f} g par mg/kg")
print(f"IC à 95 % de b [{lo:.4f} ; {hi:.4f}],"
      f" R² = {m.rsquared:.2f}")

# 3. Vérifier : résidus contre valeurs prévues
fig, ax = plt.subplots(figsize=(4, 1.8),
                       layout="constrained")
ax.scatter(m.fittedvalues, m.resid, s=12)
ax.axhline(0, color="0.5", lw=0.8)    # résidu nul
ax.set(xlabel="biomasse prévue (g)",
       ylabel="résidu (g)")
fig.savefig("residus.png", dpi=200)
