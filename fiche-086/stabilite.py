import json
from pathlib import Path
import pandas as pd
from statsmodels.stats.proportion import \
    proportion_confint
ABR = {"t sur les logarithmes": "t/log",
       "Mann-Whitney": "MW",
       "différence significative": "sig.",
       "pas de différence significative":
           "non sig."}  # abréviations
rep = [json.loads(f.read_text("utf-8")) for f in
       sorted(Path("reponses").glob("*.json"))]
d = pd.DataFrame([r["reponse"] for r in rep])
d = d.replace(ABR)
d["s"] = [r["cible"] for r in rep]  # r1 à r5 : r
d["s"] = d.s.replace(r"^r\d$", "r", regex=True)

def accord(x):  # x : les réponses d'une série
    n = len(x)  # puis c : effectifs décroissants
    c = x.value_counts().sort_index().sort_values(
        ascending=False, kind="stable")
    lo, hi = proportion_confint(c.iloc[0], n,
                                method="wilson")
    paires = (c * (c - 1)).sum() / (n * (n - 1))
    return (f"{c.index[0]} {c.iloc[0]}/{n} "
            f"[{lo:.2f}-{hi:.2f}] dist {len(c)}"
            f" paires {paires:.2f}")

for s, g in d.groupby("s"):  # une série
    s = f"{s:<2}"
    print(s, "test  ", accord(g.test))
    print(s, "concl.", accord(g.conclusion))
    p = g.p_valeur
    print(s, f"p      {p.min():.4f} à",
          f"{p.max():.4f} ({p.nunique()} val.)")
