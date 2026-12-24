import json
from pathlib import Path
import numpy as np
from sklearn.feature_extraction import text

def lire(f):  # un objet JSON par ligne
    t = Path(f).read_text("utf-8")
    return [json.loads(l) for l in t.splitlines()]

PASSAGES = {p["id"]: p["texte"]  # 10 passages
            for p in lire("passages.jsonl")}
QUESTIONS = lire("questions.jsonl")  # 12
ids = np.array(list(PASSAGES))
REPR = {"mots": text.TfidfVectorizer(),  # mots
        "car.": text.TfidfVectorizer(  # 3-5 car.
            analyzer="char_wb", ngram_range=(3, 5))}

# 1. Classer les passages pour chaque question
def classer(vec):  # par question : ids classés
    vp = vec.fit_transform(list(PASSAGES.values()))
    vq = vec.transform([q["question"]
                        for q in QUESTIONS])
    sim = (vq @ vp.T).toarray()  # cosinus
    return [ids[np.argsort(-s, kind="stable")]
            for s in sim]

# 2. Rappel@k et précision@k
def mesurer(rangs, k):
    rap, prec, rates = [], [], []
    for q, rang in zip(QUESTIONS, rangs):
        attendus = q["attendus"]  # [] : hors corpus
        if not attendus:
            continue
        trouves = np.isin(rang[:k], attendus).sum()
        rap.append(trouves / len(attendus))
        prec.append(trouves / k)
        if trouves < len(attendus):
            rates.append(q["id"])
    return (np.mean(rap), np.mean(prec),
            " ".join(rates) or "aucun")

if __name__ == "__main__":
    print("repr  k  rappel  préc.  ratés")
    for nom, vec in REPR.items():
        for k in (1, 3):
            r, p, x = mesurer(classer(vec), k)
            print(f"{nom}  {k}  {r:.2f}    {p:.2f}"
                  f"  {x}")
