import json
from pathlib import Path
import numpy as np
from sklearn.feature_extraction import text
def lire(f):  # un objet JSON par ligne
    t = Path(f).read_text("utf-8")
    return [json.loads(l) for l in t.splitlines()]

P = {p["id"]: p["texte"]  # 10 passages
     for p in lire("passages.jsonl")}
Q = lire("questions.jsonl")  # 12 questions
ids = np.array(list(P))
REPR = {"mots": text.TfidfVectorizer(),  # mots
        "car.": text.TfidfVectorizer(  # 3-5 car.
            analyzer="char_wb", ngram_range=(3, 5))}

def classer(vec):  # par question : ids classés
    M = vec.fit_transform(list(P.values()))
    S = vec.transform([q["question"] for q in Q])
    S = (S @ M.T).toarray()  # cosinus
    return [ids[np.argsort(-s, kind="stable")]
            for s in S]

def mesurer(rangs, k):
    rap, prec, rates = [], [], []
    for q, r in zip(Q, rangs):
        att = q["attendus"]  # vide : sans réponse
        if not att:
            continue
        n = np.isin(r[:k], att).sum()  # trouvés
        rap.append(n / len(att))  # rappel@k
        prec.append(n / k)        # précision@k
        rates += [q["id"]] if n < len(att) else []
    return (np.mean(rap), np.mean(prec),
            " ".join(rates) or "aucun")

if __name__ == "__main__":
    print("repr  k  rappel  préc.  ratés")
    for nom, vec in REPR.items():
        for k in (1, 3):
            r, p, x = mesurer(classer(vec), k)
            print(f"{nom}  {k}  {r:.2f}    {p:.2f}"
                  f"  {x}")
