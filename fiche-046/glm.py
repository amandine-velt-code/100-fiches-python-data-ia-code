import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

# 1. Logistique : germé (1) ou non (0)
g = pd.read_csv("graines.csv")
m1 = smf.glm("germe ~ dose + C(temp)", g,
             family=sm.families.Binomial()).fit()
ic = m1.conf_int()                 # IC de Wald
ic.columns = ["2.5 %", "97.5 %"]
ic.insert(0, "OR", m1.params)
print(np.exp(ic).round(2))         # OR, modèle 1

# 2. Poisson : comptages, durée d'observation
p = pd.read_csv("pucerons.csv")
m2 = smf.glm("pucerons ~ variete", p,
             family=sm.families.Poisson(),
             exposure=p["jours"]).fit()  # offset
disp = m2.pearson_chi2 / m2.df_resid
print("dispersion :", round(disp, 1))   # > 1

# 3. Binomiale négative si surdispersion
m3 = smf.negativebinomial(
    "pucerons ~ variete", p,
    exposure=p["jours"]).fit(disp=False)  # muet
ic = m3.conf_int().drop("alpha")  # 1/theta de R
ic.columns = ["2.5 %", "97.5 %"]
ic.insert(0, "RT", m3.params)
print(np.exp(ic).round(2))         # RT, modèle 3
