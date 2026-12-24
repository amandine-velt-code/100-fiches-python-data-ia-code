import pandas as pd
import statsmodels.formula.api as smf

d = pd.read_csv("croissance.csv")  # format long
d["sem_c"] = d["semaine"] - 2.5  # 0 : mi-essai
f = "hauteur ~ sem_c * engrais"
g = d["plante"]

modeles = {
  # 144 lignes vues comme indépendantes (faux)
  "naïf": smf.ols(f, d).fit(),
  # hauteur propre à chaque plant
  "intercept": smf.mixedlm(f, d, groups=g).fit(),
  # hauteur et vitesse propres à chaque plant
  "+ pente": smf.mixedlm(
      f, d, groups=g, re_formula="~sem_c").fit(),
}

print("effet (e.-t.)  engrais      sem_c:engrais")
for nom, m in modeles.items():
    e = [f"{m.params[t]:.2f} ({m.bse[t]:.2f})"
         for t in ("engrais", "sem_c:engrais")]
    print(f"{nom:14} {e[0]:12} {e[1]}")

m = modeles["+ pente"]
print(m.cov_re.round(2))  # variances entre plants
print("résiduelle", round(m.scale, 2))
