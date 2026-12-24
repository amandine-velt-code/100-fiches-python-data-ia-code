"""Fiche 73 (dans le dépôt du code du livre) : les données, la recherche « vectorielle » et
les mesures, reprises de la fiche 74 (recherche.py).

- passages.jsonl : 30 passages de protocoles de laboratoire écrits pour
  l'exemple ; questions.jsonl : 14 questions, leur type (exact,
  reformulé, synonyme) et leur passage attendu.
- cosinus(q) : TF-IDF sur des bouts de 3 à 5 caractères (char_wb), comme
  la fiche 74 ; un substitut de modèle d'embedding, qui rapproche les
  formes voisines d'un mot mais pas les synonymes.
- mesurer(cl) : R@1, R@3 et MRR (fiche 74), un seul passage attendu par
  question ; rang infini (1/rang = 0) s'il est absent du classement.
"""
import json

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def lire(f):  # un objet JSON par ligne
    with open(f, encoding="utf-8") as h:
        return [json.loads(ligne) for ligne in h]


P = lire("passages.jsonl")   # 30 passages
Q = lire("questions.jsonl")  # 14 questions
TXT = {p["id"]: p["texte"] for p in P}
ids, T = list(TXT), list(TXT.values())

vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
M = vec.fit_transform(T)  # lignes de norme 1


def cosinus(q):
    return M @ vec.transform([q]).toarray()[0]


def mesurer(cl, qs=Q):  # R@1, R@3, MRR
    r = np.array([cl[q["id"]].index(a) + 1
                  if (a := q["attendus"][0]) in cl[q["id"]] else np.inf
                  for q in qs])  # rang du passage attendu
    return (r == 1).mean(), (r <= 3).mean(), (1 / r).mean()

QUESTIONS, TEXTES = Q, T  # noms longs, pour le code imprimé
