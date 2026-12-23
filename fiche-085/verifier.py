import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

df = pd.read_csv("souris.csv", na_values=[-99])
df["gain"] = df["poids_j28"] - df["poids_j0"]
# 1. Combien de souris ont vraiment servi ?
n = df["gain"].notna().sum()
# 2. L'écart des moyennes annoncé (1,4 g) ?
m = df.groupby("groupe")["gain"].mean()
ecart = m["traite"] - m["temoin"]
# 3. Le test de l'IA : Student, par souris
d = df.dropna(subset="gain")
temoin = d.loc[d["groupe"] == "temoin", "gain"]
traite = d.loc[d["groupe"] == "traite", "gain"]
p_ia = stats.ttest_ind(temoin, traite).pvalue
# 4. Le plan : moyenne par cage (sans les NA),
# puis régression avec le sexe (ols)
cages = (df.groupby(["cage", "groupe", "sexe"],
                    as_index=False)["gain"].mean())
fit = smf.ols("gain ~ groupe + sexe",
              data=cages).fit()
p_plan = fit.pvalues["groupe[T.traite]"]
ic = fit.conf_int().loc["groupe[T.traite]"]
# 5. Le Shapiro-Wilk annoncé (p = 0,41) ?
moy = d.groupby("groupe")["gain"].transform("mean")
p_sw = stats.shapiro(d["gain"] - moy).pvalue
print(f"souris utilisées : {n}")
print(f"écart traité-témoin : {ecart:.2f} g")
print(f"p par souris (IA) : {p_ia:.3f}")
print(f"p par cage (plan) : {p_plan:.3f}")
print(f"IC 95 % : [{ic[0]:.2f} ; {ic[1]:.2f}] g")
print(f"Shapiro (résidus) : {p_sw:.2f}")
