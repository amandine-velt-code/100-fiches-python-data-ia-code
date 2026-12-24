import re
from collections import Counter
import numpy as np
from donnees import (QUESTIONS, TEXTES, cosinus,
                     ids, mesurer)

VIDES = set("""le la les de du des d l un une et
à en on se s t il est quel quelle""".split())

def mots(texte):  # minuscules, sans mots vides
    tous = re.findall(r"\w+", texte.lower())
    return [m for m in tous if m not in VIDES]

# 1. BM25 (Robertson et Zaragoza, éq. 3.15)
docs = [mots(t) for t in TEXTES]  # 30 passages
nb_docs = len(docs)
longueurs = np.array([len(d) for d in docs])
nb_avec = Counter(m for d in docs for m in set(d))

def bm25(question, k1=1.2, b=0.75):
    # B de la formule : pénalise les longs passages
    B = 1 - b + b * longueurs / longueurs.mean()
    score = np.zeros(nb_docs)
    for m in mots(question):
        tf = np.array([d.count(m) for d in docs])
        n = nb_avec[m]  # passages qui contiennent m
        idf = np.log((nb_docs - n + .5) / (n + .5))
        score += idf * tf / (k1 * B + tf)
    return score

def classer(score, nb=10):  # nb meilleurs, > 0
    ordre = np.argsort(-score, kind="stable")[:nb]
    return [ids[i] for i in ordre if score[i] > 0]

# 2. Fusion RRF : somme des 1/(60 + rang)
def rrf(*classements, k=60):
    total = Counter()
    for cl in classements:
        for rang, p in enumerate(cl, start=1):
            total[p] += 1 / (k + rang)
    return sorted(total, key=lambda p: -total[p])

# 3. Les classements, par question
RECHERCHES = {"BM25": bm25, "vecteurs": cosinus}
CLASSEMENTS = {
    nom: {q["id"]: classer(f(q["question"]))
          for q in QUESTIONS}
    for nom, f in RECHERCHES.items()}
lex = CLASSEMENTS["BM25"]
vect = CLASSEMENTS["vecteurs"]
CLASSEMENTS["RRF"] = {i: rrf(lex[i], vect[i])
                      for i in lex}

if __name__ == "__main__":
    types = ("exact", "reformulé", "synonyme")
    groupes = [[q for q in QUESTIONS
                if q["type"] == t] for t in types]
    print("MRR        tout  exact refor syno")
    for nom, cl in CLASSEMENTS.items():
        mrr = [mesurer(cl, g)[2]  # [2] : le MRR
               for g in [QUESTIONS, *groupes]]
        ligne = "  ".join(f"{x:.2f}" for x in mrr)
        print(f"{nom:9}  {ligne}")
