import numpy as np

h = np.array([[12.0, 18.5, 25.1, 31.0],
              [10.2, 15.9, 22.4, 27.8],
              [13.1, 19.7, 26.0, 33.5]])

print(h.mean().round(2))     # tout le tableau
print(h.mean(axis=0).round(2))  # par semaine
print(h.mean(axis=1).round(2))  # par plant
print(np.diff(h, axis=1))    # 4 semaines, 3 écarts

# Diffusion : (3, 4) - (4,) -> écart à la
# moyenne de chaque semaine
ecarts = h - h.mean(axis=0)
print(ecarts.round(1))

print(h[h > 30])             # masque booléen
print(np.where(h > 30, "haut", "-")[:, -1])
