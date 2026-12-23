"""Chiffres cités dans le texte (script du dépôt du code du livre) : p exacte
(toutes les répartitions), comptage bilatéral des |écarts|,
erreur-type bootstrap et de Welch, IC des médianes, maximum
bootstrap, couverture réelle des IC à 95 % avec 10 valeurs d'une
loi asymétrique. Sortie : sortie_limites.txt."""
import math

import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("essai.csv")
h = df.groupby("traitement")["hauteur_cm"]
a = h.get_group("azote").to_numpy()
b = h.get_group("temoin").to_numpy()


def d_moy(x, y, axis=-1):
    return x.mean(axis) - y.mean(axis)


def d_med(x, y, axis=-1):
    return np.median(x, axis=axis) - np.median(y, axis=axis)


print("répartitions possibles :", math.comb(24, 12))
ex = stats.permutation_test((a, b), d_moy, n_resamples=np.inf,
                            batch=200_000)
print(f"p exacte : {ex.pvalue:.4f}")
# erreur Monte-Carlo d'une p-valeur estimée avec m tirages
for p, m in ((0.0128, 9999), (0.05, 999)):
    print(f"erreur Monte-Carlo p={p}, m={m} :"
          f" {math.sqrt(p * (1 - p) / m):.4f}")

# mêmes tirages que reechantillonner.py (rng=44)
pm = stats.permutation_test((a, b), d_moy, n_resamples=9999, rng=44)
k = int((np.abs(pm.null_distribution) >= abs(pm.statistic) - 1e-9).sum())
print(f"SciPy bilatéral : {pm.pvalue:.4f} ; |écarts| >= observé :"
      f" {k}, (k + 1) / 10 000 = {(k + 1) / 10_000:.4f}")
for m in ("percentile", "BCa"):
    ic = stats.bootstrap((a, b), d_med, n_resamples=9999, rng=44,
                         method=m).confidence_interval
    print(f"médianes {m} : [{ic.low:.2f} ; {ic.high:.2f}]")
r = stats.bootstrap((a, b), d_moy, n_resamples=9999, rng=44)
w = stats.ttest_ind(a, b, equal_var=False)
se_w = (a.mean() - b.mean()) / w.statistic
print(f"erreur-type bootstrap : {r.standard_error:.2f},"
      f" Welch : {se_w:.2f}, rapport {r.standard_error / se_w:.3f}"
      f" (racine(11/12) = {math.sqrt(11 / 12):.3f})")

n = 12
print(f"plantes absentes d'un rééchantillon de 12 :"
      f" {(1 - 1 / n) ** n:.3f}")
rng = np.random.default_rng(44)
idx = rng.integers(0, n, (9999, n))
print(f"max bootstrap = max observé : "
      f"{(a[idx].max(axis=1) == a.max()).mean():.3f}"
      f" (théorie {1 - (1 - 1 / n) ** n:.3f})")
print("max bootstrap > max observé :",
      int((a[idx].max(axis=1) > a.max()).sum()))

# couverture : 10 000 échantillons de 10 valeurs, loi
# exponentielle de moyenne 1 (asymétrique)
x = np.random.default_rng(44).exponential(1, (10_000, 10))
for m in ("percentile", "BCa"):
    ic = stats.bootstrap((x,), np.mean, axis=-1, method=m,
                         n_resamples=1999, rng=44,
                         batch=200).confidence_interval
    print(f"couverture {m} : "
          f"{((ic.low <= 1) & (1 <= ic.high)).mean():.3f}")
ic = stats.ttest_1samp(x, 1, axis=-1).confidence_interval()
print(f"couverture t : "
      f"{((ic.low <= 1) & (1 <= ic.high)).mean():.3f}")
