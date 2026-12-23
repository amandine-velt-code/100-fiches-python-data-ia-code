import numpy as np
import pandas as pd
from scipy import stats

df = pd.read_csv("mesures.csv")      # 30 plantes
print(df.describe().round(1))    # résumé

h = df["hauteur_cm"]
n = h.count()                    # non vides
q1, q3 = h.quantile([0.25, 0.75])    # quartiles
print(f"écart-type (pandas) : {h.std():.2f}")
print(f"écart-type (numpy)  : {np.std(h):.2f}")
print(f"écart interquartile : {q3 - q1:.1f}")

# Incertitude sur la moyenne
sem = h.std() / np.sqrt(n)           # erreur-type
bas, haut = stats.t.interval(
    0.95, n - 1, loc=h.mean(), scale=sem)
print(f"moyenne {h.mean():.1f},"
      f" erreur-type {sem:.2f},"
      f" IC à 95 % [{bas:.1f} ; {haut:.1f}]")

# Une mesure asymétrique : moyenne tirée vers
# la queue, médiane stable
c = df["nitrate_mg_kg"]
print(f"nitrate : moyenne {c.mean():.1f},"
      f" médiane {c.median():.1f}")
print(f"asymétrie : {c.skew():.2f} brute,"
      f" {np.log10(c).skew():.2f} en log10")
