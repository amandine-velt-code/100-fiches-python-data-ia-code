import numpy as np
from sklearn.datasets import make_moons

# Données : 2 mesures par point, classe 0 ou 1
X, y = make_moons(400, noise=0.2, random_state=44)
y = y.reshape(-1, 1)                # colonne
Xa, ya = X[:300], y[:300]           # apprentissage
Xv, yv = X[300:], y[300:]           # validation

rng = np.random.default_rng(44)     # graine
W1 = rng.normal(0, 1, (2, 8))  # 2 -> 8 neurones
b1 = np.zeros(8)                    # biais
W2 = rng.normal(0, 1, (8, 1))  # 8 -> 1 sortie
b2 = np.zeros(1)
lr = 0.5                            # taux d'appr.

def avant(X):                       # propagation
    h = np.tanh(X @ W1 + b1)        # couche cachée
    z = h @ W2 + b2                 # score
    p = 1 / (1 + np.exp(-z))        # sigmoïde
    return h, p

def perte(p, y):                    # log loss
    p = np.clip(p, 1e-7, 1 - 1e-7)
    return -np.mean(y * np.log(p)
                    + (1 - y) * np.log(1 - p))

for epoque in range(1, 2001):
    h, p = avant(Xa)
    if epoque in (1, 100, 1000, 2000):  # suivi
        pv = avant(Xv)[1]
        acc = np.mean((pv > 0.5) == yv)
        pa, pval = perte(p, ya), perte(pv, yv)
        print(f"époque {epoque:4d}  perte {pa:.3f}"
              f" / {pval:.3f}  exact. {acc:.2f}")
    # Rétropropagation (dérivation en chaîne)
    dz2 = (p - ya) / len(Xa)        # pente perte
    dW2, db2 = h.T @ dz2, dz2.sum(0)
    dz1 = (dz2 @ W2.T) * (1 - h**2) # tanh'
    dW1, db1 = Xa.T @ dz1, dz1.sum(0)
    # Descente de gradient : un pas vers le bas
    W1 -= lr * dW1; b1 -= lr * db1
    W2 -= lr * dW2; b2 -= lr * db2
