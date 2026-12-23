import re
from collections import Counter
import numpy as np
from donnees import Q, T, cosinus, ids, mesurer
VIDES = set("""le la les de du des d l un une et
à en on se s t il est quel quelle""".split())
def mots(t):  # minuscules, sans mots vides
    return [m for m in re.findall(r"\w+", t.lower())
            if m not in VIDES]
# 1. BM25 (Robertson et Zaragoza, éq. 3.15)
D = [mots(t) for t in T]  # 30 passages
N, L = len(D), np.array([len(d) for d in D])
n = Counter(m for d in D for m in set(d))
def bm25(q, k1=1.2, b=0.75):
    B = 1 - b + b * L / L.mean()  # longueur
    s = np.zeros(N)
    for m in mots(q):
        tf = np.array([d.count(m) for d in D])
        idf = np.log((N - n[m] + .5) / (n[m] + .5))
        s += idf * tf / (k1 * B + tf)
    return s
def classer(s, fen=10):  # 10 meilleurs, score > 0
    o = np.argsort(-s, kind="stable")[:fen]
    return [ids[i] for i in o if s[i] > 0]
# 2. Fusion RRF : somme des 1/(60 + rang)
def rrf(*classements, k=60):
    tot = Counter()
    for c in classements:
        for r, i in enumerate(c, start=1):
            tot[i] += 1 / (k + r)
    return sorted(tot, key=lambda i: -tot[i])
CL = {"BM25": bm25, "vecteurs": cosinus}
CL = {nom: {q["id"]: classer(f(q["question"]))
            for q in Q} for nom, f in CL.items()}
lex, vect = CL["BM25"], CL["vecteurs"]
CL["RRF"] = {i: rrf(lex[i], vect[i]) for i in lex}

if __name__ == "__main__":
    G = {t: [q for q in Q if q["type"] == t] for t
         in ("exact", "reformulé", "synonyme")}
    print("MRR        tout  exact refor syno")
    for nom, cl in CL.items():
        v = [mesurer(cl, x)[2]  # [2] : MRR
             for x in [Q, *G.values()]]
        print(f"{nom:9}", *(f"{x:.2f}" for x in v),
              sep="  ")
