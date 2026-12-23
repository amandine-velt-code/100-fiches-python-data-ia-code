import numpy as np
from scipy.stats import norm

# R tests A/A (aucun effet), J jours, m visiteurs
# par jour et par variante (trafic moyen)
rng = np.random.default_rng(96)
R, J, m = 10_000, 14, 1100
k = rng.binomial(m, 0.10, (R, J, 2)).cumsum(1)
n = m * np.arange(1, J + 1)  # cumul par variante
pa, pb = k[..., 0] / n, k[..., 1] / n
q = (pa + pb) / 2            # taux commun
z = abs(pb - pa) / np.sqrt(q * (1 - q) * 2 / n)
for s in (0.05, 0.05 / J):  # seuil, seuil/14
    sig = z > norm.ppf(1 - s / 2)  # p < s
    print(f"seuil {s:.4f} : à J14 seul",
          f"{sig[:, -1].mean():.3f}, chaque jour",
          f"{sig.any(axis=1).mean():.3f}")
