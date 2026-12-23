import numpy as np
import pandas as pd
import statsmodels.api as sm
k = pd.read_csv("comptages.csv", index_col=0)
ech = pd.read_csv("echantillons_rnaseq.csv",
                  index_col=0)
k = k[ech.index]              # même ordre que ech
k = k[(k >= 10).sum(axis=1) >= 4]        # filtre
lk = np.log(k[(k > 0).all(axis=1)])
sf = np.exp(lk.sub(lk.mean(axis=1), 0).median())
off = np.log(sf)  # taille : médiane des ratios
X = pd.DataFrame({"const": 1.0,    # ~ lot + traite
                  "lotB": (ech["lot"] == "B") * 1.0,
                  "traite": ech["traite"] * 1.0})
def disp(y):              # dispersion (moments)
    mu = sm.GLM(y, X, family=sm.families.Poisson(),
                offset=off).fit().mu
    return (((y - mu)**2 - mu) / mu**2).sum() / 5
a = k.apply(disp, axis=1)  # 5 = 8 éch. - 3 coef.
v = pd.read_csv("verite.csv", index_col=0)
vrai = v.loc[k.index, "log2fc_vrai"] != 0  # connue
def tester(y, alpha):     # GLM binomial négatif
    nb = sm.families.NegativeBinomial(alpha=alpha)
    f = sm.GLM(y, X, family=nb, offset=off).fit()
    return f.pvalues["traite"]       # test de Wald
print("dispersion  retenus  vrais pos.  faux pos.")
for nom, al in {"par gène": a.clip(lower=1e-8),
                "vraie": v["alpha_vrai"]}.items():
    p = [tester(k.loc[g], al[g]) for g in k.index]
    ok = sm.stats.fdrcorrection(p, 0.05)[0]  # BH
    vp, fp = (ok & vrai).sum(), (ok & ~vrai).sum()
    print(f"{nom:10} {ok.sum():8} {vp:11} {fp:10}")
