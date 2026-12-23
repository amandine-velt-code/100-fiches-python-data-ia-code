# Effet de la température sur le mot suivant
import numpy as np

# « Le chat dort sur le… » : scores inventés
mots = ["canapé", "lit", "toit", "clavier"]
scores = np.array([3.0, 2.5, 1.0, 0.2])

for t in [0.2, 1.0, 2.0]:
    # Softmax : diviser par t, exponentielle,
    p = np.exp(scores / t)
    # puis normaliser (total = 100 %)
    p = p / p.sum()
    # end="" : rester sur la même ligne
    print(f"T = {t} :", end="")
    for m, x in zip(mots, p):
        print(f" {m} {x:.0%}", end="")
    print()
