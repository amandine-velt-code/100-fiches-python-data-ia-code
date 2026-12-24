import numpy as np
import pandas as pd
import statsmodels.api as sm

comptes = pd.read_csv("comptages.csv", index_col=0)
ech = pd.read_csv("echantillons_rnaseq.csv",
                  index_col=0)
comptes = comptes[ech.index]  # même ordre que ech
garde = (comptes >= 10).sum(axis=1) >= 4  # filtre
comptes = comptes[garde]

# 1. Taille de librairie : médiane des ratios
log_c = np.log(comptes[(comptes > 0).all(axis=1)])
ratios = log_c.sub(log_c.mean(axis=1), axis=0)
tailles = np.exp(ratios.median())
decalage = np.log(tailles)  # offset du GLM
plan = pd.DataFrame({        # ~ lot + traite
    "const": 1.0,
    "lotB": (ech["lot"] == "B") * 1.0,
    "traite": ech["traite"] * 1.0})

# 2. Dispersion de chaque gène, seul (moments)
def dispersion(y):
    poisson = sm.families.Poisson()
    mu = sm.GLM(y, plan, family=poisson,
                offset=decalage).fit().mu
    ecarts = ((y - mu) ** 2 - mu) / mu ** 2
    return ecarts.sum() / 5  # 8 éch. - 3 coef.

alpha_gene = comptes.apply(dispersion, axis=1)

# 3. GLM binomial négatif et test de Wald
def tester(y, alpha):
    nb = sm.families.NegativeBinomial(alpha=alpha)
    ajust = sm.GLM(y, plan, family=nb,
                   offset=decalage).fit()
    return ajust.pvalues["traite"]

# 4. Bilan face à la vérité (simulée)
verite = pd.read_csv("verite.csv", index_col=0)
vrai = verite.loc[comptes.index, "log2fc_vrai"] != 0
DISPERSIONS = {
    "par gène": alpha_gene.clip(lower=1e-8),
    "vraie": verite["alpha_vrai"]}
print("dispersion  retenus  vrais pos.  faux pos.")
for nom, alphas in DISPERSIONS.items():
    p = [tester(comptes.loc[g], alphas[g])
         for g in comptes.index]
    ok = sm.stats.fdrcorrection(p, 0.05)[0]  # BH
    vp, fp = (ok & vrai).sum(), (ok & ~vrai).sum()
    print(f"{nom:10} {ok.sum():8} {vp:11} {fp:10}")
