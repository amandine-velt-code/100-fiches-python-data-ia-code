"""Fiche 72 (dans le dépôt du code du livre) : durée d'une recherche EXACTE des 10 plus
proches voisins avec NumPy (produit matriciel + argpartition), pour
10 000, 100 000 et 500 000 vecteurs de 384 dimensions en float32.
Vecteurs aléatoires normalisés : la durée d'une recherche exacte ne
dépend pas du contenu des vecteurs, seulement de leur nombre et de
leur dimension. Médiane de 30 requêtes, un seul processus."""
import time

import numpy as np

rng = np.random.default_rng(72)
D, K = 384, 10
print(f"{'vecteurs':>9} {'mémoire':>8} {'par requête':>12}")
for n in (10_000, 100_000, 500_000):
    X = rng.standard_normal((n, D), dtype=np.float32)
    X /= np.sqrt(np.einsum("ij,ij->i", X, X))[:, None]
    X @ X[0]                              # mise en route, non chronométrée
    durees = []
    for j in range(30):
        q = X[j]
        t0 = time.perf_counter()
        sim = X @ q                       # cosinus (norme 1)
        top = np.argpartition(-sim, K)[:K]
        top = top[np.argsort(-sim[top])]  # 10 meilleurs, triés
        durees.append(time.perf_counter() - t0)
        assert top[0] == j                # il se trouve lui-même
    ms = np.median(durees) * 1000
    n_fr = f"{n:_}".replace("_", " ")
    print(f"{n_fr:>9} {X.nbytes / 1e6:>5.0f} Mo {ms:>9.1f} ms")
    del X
