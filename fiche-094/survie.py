import numpy as np
import pandas as pd
import statsmodels.api as sm

d = pd.read_csv("cohorte.csv",
                parse_dates=["entree", "fin"])
# des dates à la durée, en mois (fiche 29)
d["mois"] = (d.fin - d.entree).dt.days / 30.4375
print(d.groupby("traitement").agg(
    n=("evt", "size"), evt=("evt", "sum"),
    age=("age", "mean")).round(1))
for g, x in d.groupby("traitement"):  # K-M
    km = sm.duration.SurvfuncRight(x.mois, x.evt)
    print(g, "médiane", round(km.quantile(.5), 1))
chi2, p = sm.duration.survdiff(
    d.mois, d.evt, d.traitement)
print(f"log-rank : chi2 = {chi2:.1f}, p = {p:.1g}")
d = d.dropna()  # cas complets (fiche 27)
for x in ["", " + age + avance"]:  # brut, ajusté
    m = sm.PHReg.from_formula(
        "mois ~ traitement" + x, d, status="evt",
        ties="efron").fit()  # ex aequo comme R
    hr, a, b = np.exp([m.params[0],
                       *m.conf_int()[0]])
    print(f"HR {hr:.2f} [{a:.2f} ; {b:.2f}]",
          f"n = {m.model.nobs}")
