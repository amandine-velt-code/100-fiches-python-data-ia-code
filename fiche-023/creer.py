import numpy as np

# 3 plants (lignes) x 4 semaines (colonnes), en cm
h = np.array([[12.0, 18.5, 25.1, 31.0],
              [10.2, 15.9, 22.4, 27.8],
              [13.1, 19.7, 26.0, 33.5]])
print(h.shape, h.ndim, h.dtype)

print(h[0, 2])       # plant 1, semaine 3
print(h[:, -1])      # dernière semaine, tous
print(h[1:, :2])     # plants 2-3, sem. 1-2

semaines = np.arange(1, 5)        # [1 2 3 4]
rng = np.random.default_rng(42)   # graine fixée
# moyenne 0, écart-type 0.5, forme de h
bruit = rng.normal(0, 0.5, size=h.shape)
print(semaines, bruit.shape)
