"""Fiche 28, dans le dépôt du code du livre :
la règle de Tukey (boîte à moustaches),
sur les mêmes données que detecter.py."""
import pandas as pd

souris = pd.read_csv("souris.csv", index_col="id")
foie = souris["foie_g"]

# hors de [Q1 - 1,5 IQR ; Q3 + 1,5 IQR]
q1, q3 = foie.quantile([0.25, 0.75])
marge = 1.5 * (q3 - q1)
tukey = (foie < q1 - marge) | (foie > q3 + marge)
print("Tukey :", foie.index[tukey].tolist())
