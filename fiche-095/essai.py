import pandas as pd
import statsmodels.formula.api as smf

essai = pd.read_csv("essai_champ.csv")
rdt = essai.rendement

# 2. Aberrants : z robuste dans chaque site
med = rdt.groupby(essai.site).transform("median")
ecart = (rdt - med).abs()
mad = 1.4826 * ecart.groupby(
    essai.site).transform("median")
print(essai[ecart / mad > 3.5])

# cahier vérifié : saisi en q/ha, remis en t/ha
s307 = essai.parcelle == "S3-07"
essai.loc[s307, "rendement"] /= 10
essai = essai.dropna()  # parcelle détruite
essai.to_csv("essai_champ_net.csv", index=False)

# 3. Site aléatoire ; bloc, variété x site dedans
bloc = {"bloc": "0 + C(bloc)"}
vxs = bloc | {"vxs": "0 + C(variete)"}
avec, sans = [smf.mixedlm(
    "rendement ~ variete", essai, groups="site",
    re_formula="1", vc_formula=vc).fit()  # REML
    for vc in (vxs, bloc)]  # avec, sans vxs
print(avec.summary().tables[1].iloc[:, [0, 1, 3]])

# 4. Interaction : rapport de vraisemblance
lrt = 2 * (avec.llf - sans.llf)
print(f"résiduelle {avec.scale:.3f}, "
      f"LRT {lrt:.2f}")
