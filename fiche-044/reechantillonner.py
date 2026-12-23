import pandas as pd
from scipy import stats

df = pd.read_csv("essai.csv")         # fiche 42
h = df.groupby("traitement")["hauteur_cm"]
az = h.get_group("azote").to_numpy()
te = h.get_group("temoin").to_numpy()

def ecart(x, y, axis=-1):    # azote − témoin
    return x.mean(axis) - y.mean(axis)

# 1. Bootstrap : tirer avec remise, par groupe
for t in ("percentile", "BCa"):
    r = stats.bootstrap((az, te), ecart, method=t,
                        n_resamples=9999, rng=44)
    lo, hi = r.confidence_interval
    print(f"{t:11} [{lo:.2f} ; {hi:.2f}]")

# 2. Permutation : mélanger les 24 étiquettes
def abs_ecart(x, y, axis=-1):    # |écart|
    return abs(ecart(x, y, axis))

p = stats.permutation_test((az, te), abs_ecart,
                           n_resamples=9999, rng=44,
                           alternative="greater")
print(f"permutation p = {p.pvalue:.4f}")

# 3. Pour comparer : IC du test t de Welch
w = stats.ttest_ind(az, te, equal_var=False)
lo, hi = w.confidence_interval()
print(f"Welch       [{lo:.2f} ; {hi:.2f}]")
