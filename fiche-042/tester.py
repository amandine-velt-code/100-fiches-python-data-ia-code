import pandas as pd
from scipy import stats

df = pd.read_csv("essai.csv")        # 24 plantes
h = df.groupby("traitement")["hauteur_cm"]
a, b = h.get_group("temoin"), h.get_group("azote")

# Deux groupes indépendants, mesure continue
t = stats.ttest_ind(a, b, equal_var=False)  # Welch
u = stats.mannwhitneyu(a, b, method="exact")
print(f"t de Welch     p = {t.pvalue:.4f}")
print(f"Mann-Whitney   p = {u.pvalue:.4f}")

# Deux variables qualitatives : tableau 2 x 2
tab = pd.crosstab(df["traitement"], df["fleurie"])
print(tab)
chi = stats.chi2_contingency(tab)
print("effectifs attendus :",
      chi.expected_freq.round(1).ravel())
fis = stats.fisher_exact(tab)
print(f"chi-deux       p = {chi.pvalue:.4f}")
print(f"Fisher exact   p = {fis.pvalue:.4f}")
