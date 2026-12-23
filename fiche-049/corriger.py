import pandas as pd
from statsmodels.stats import multitest

df = pd.read_csv("pvaleurs.csv")    # 1 000 gènes
vrai = df["vrai_effet"]              # simulé

print("méthode     découvertes  vraies  fausses")
for nom in ["none", "bonferroni", "holm", "fdr_bh"]:
    if nom == "none":                # brut
        rejet = df["p"] < 0.05
    else:
        p_corr = multitest.multipletests(
            df["p"], method=nom)[1]  # p corrigées
        rejet = p_corr < 0.05
    nom = nom.replace("fdr_bh", "BH")  # nom de R
    print(f"{nom:<11} {rejet.sum():>11}"
          f" {(rejet & vrai).sum():>7}"
          f" {(rejet & ~vrai).sum():>8}")
