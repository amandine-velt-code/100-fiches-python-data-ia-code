import pandas as pd
import statsmodels.formula.api as smf

d = pd.read_csv("essai_champ.csv")
y = d.rendement
# aberrants : z robuste par site (fiche 28)
med = y.groupby(d.site).transform("median")
mad = 1.4826 * (y - med).abs().groupby(
    d.site).transform("median")
print(d[(y - med).abs() / mad > 3.5])
# cahier vérifié : saisi en q/ha, remis en t/ha
d.loc[d.parcelle == "S3-07", "rendement"] /= 10
d = d.dropna()  # parcelle détruite (fiche 27)
d.to_csv("essai_champ_net.csv", index=False)
# site aléatoire ; bloc et variété x site dedans
bloc = {"bloc": "0 + C(bloc)"}
vxs = bloc | {"vxs": "0 + C(variete)"}
m, m0 = [smf.mixedlm(
    "rendement ~ variete", d, groups="site",
    re_formula="1", vc_formula=v).fit()  # REML
    for v in (vxs, bloc)]  # avec, sans vxs
print(m.summary().tables[1].iloc[:, [0, 1, 3]])
# interaction : test du rapport de vraisemblance
print(f"résiduelle {m.scale:.3f}, LRT"
      f" {2 * (m.llf - m0.llf):.2f}")
