import json, math, sys
import pandas as pd
from statsmodels.stats import proportion as sp
from agent import repondre

K = 5                        # essais par cas
cas = pd.read_json(sys.argv[1], lines=True)  # jeu
with open("traces.jsonl", "w") as f:
    for q in cas.question.repeat(K):  # K fois
        print(json.dumps(repondre(q),
              ensure_ascii=False), file=f)

# L'évaluation ne lit que les traces
t = pd.read_json("traces.jsonl", lines=True)
t = t.merge(cas, on="question")
vus = t.appels.map(lambda a: {n for n, _ in a})
t["outils"] = [set(r) <= v and not set(i) & v
               for v, r, i in zip(vus, t.requis,
                                  t.interdits)]
t["budget"] = ((t.tours <= t.max_tours)
               & (t.jetons <= t.max_jetons))
t["texte"] = [a in r for a, r     # attendu dit ?
              in zip(t.attendu, t.reponse)]
t["ok"] = t.outils & t.budget & t.texte

cols = ["ok", "outils", "budget", "texte", "tours",
        "jetons"]
c = t.groupby("id")[cols].mean()   # moyennes
c["jetons"] = c.jetons.round().astype(int)
r = t.groupby("id").ok.sum()  # réussites
b, h = sp.proportion_confint(r, K, method="wilson")
c["IC95"] = [f"{x:.0%}-{y:.0%}"
             for x, y in zip(b, h)]
print(c.round(1).to_string())

p = {k: (r.map(lambda x: math.comb(x, k))
         / math.comb(K, k)).mean()
     for k in (1, 3, 5)}  # pass^k : k sur k OK
print(*(f"pass^{k} = {v:.3f}"
        for k, v in p.items()), sep=" ; ")
