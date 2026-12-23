import numpy as np, pandas as pd
from scipy.stats import ks_2samp
from sklearn.metrics import roc_auc_score
from charger import charger

def psi(ref, lot, k=10):  # déciles de ref
    b = np.quantile(ref, np.linspace(0, 1, k + 1))
    b[0], b[-1] = -np.inf, np.inf
    p = np.histogram(ref, b)[0] / len(ref)
    q = np.histogram(lot, b)[0] / len(lot)
    q = np.clip(q, 1e-4, None)    # pas de log(0)
    return np.sum((q - p) * np.log(q / p))

modele, meta = charger()
ref = pd.read_csv(meta["donnees"])
lots = pd.read_csv("lots_2026.csv")
print("lot      variable  D     p-val   PSI")
for nom, lot in lots.groupby("lot", sort=False):
    for v in ["humidite", "temp"]:  # sans y
        ks = ks_2samp(ref[v], lot[v])
        i = psi(ref[v], lot[v])
        print(f"{nom:8} {v:9} {ks.statistic:.2f}"
              f"  {ks.pvalue:.0e}  {i:.2f}",
              "ALERTE" if i > 0.25 else "")
    y = lot.pop("malade")         # connu plus tard
    p = modele.predict_proba(lot)[:, 1]
    auc = roc_auc_score(y, p)
    print(f"  prédit {p.mean():.0%}, observé "
          f"{y.mean():.0%}, AUC {auc:.2f}", "ALERTE"
          if auc < meta["auc_test"] - 0.05 else "")
