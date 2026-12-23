import json
import re
import unicodedata
from pathlib import Path

import numpy as np

# 12 questions, une réponse de référence et les
# réponses de deux versions d'un assistant (A, B)
lignes = Path("cas.jsonl").read_text("utf-8")
cas = [json.loads(ligne)
       for ligne in lignes.splitlines()]

def normaliser(t):
    # minuscules, sans accents, découpé en mots
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t
                if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9/]+", t)

# 1. Exact : la réponse égale la référence
def exact(rep, ref):
    return normaliser(rep) == normaliser(ref)

# 2. Contient : tous les mots de la référence
#    sont dans la réponse
def contient(rep, ref):
    return set(normaliser(ref)) <= set(
        normaliser(rep))

# moyenne de True/False = part de réussite
for v in "AB":
    e = np.mean([exact(c[v], c["reference"])
                 for c in cas])
    k = np.mean([contient(c[v], c["reference"])
                 for c in cas])
    print(f"{v} : exact {e:.0%}  contient {k:.0%}")

# 3. A meilleur que B ? Différence par question
#    (1, 0 ou -1), puis bootstrap apparié
d = np.array([contient(c["A"], c["reference"])
              - contient(c["B"], c["reference"])
              for c in cas], dtype=float)
rng = np.random.default_rng(49)  # graine
boot = [rng.choice(d, d.size, replace=True)
        .mean()
        for _ in range(10_000)]
bas, haut = np.percentile(boot, [2.5, 97.5])
print(f"A - B : {d.mean():+.2f}"
      f"  IC 95 % [{bas:+.2f} ; {haut:+.2f}]")
