import numpy as np

x = np.array([42.5, np.nan, 38.0])
print(x.mean(), np.nanmean(x))
print(np.isnan(x))

a = np.arange(6)
vue = a[:3]          # une vue, pas une copie
vue[0] = 99
print(a)             # a est modifié !
b = a[:3].copy()     # copie indépendante
b[0] = 0
print(a)             # a garde 99
