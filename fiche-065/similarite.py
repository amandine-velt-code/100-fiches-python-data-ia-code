import numpy as np
from sklearn.decomposition import TruncatedSVD
from sklearn.feature_extraction.text import (
    TfidfVectorizer)

docs = [
    "le blé manque d'eau en juillet",
    "la sécheresse réduit le rendement du blé",
    "irriguer le maïs en période de sécheresse",
    "le mildiou attaque la vigne après la pluie",
    "traiter la vigne contre le mildiou",
    "la pluie favorise les maladies de la vigne",
]
# 1. Texte -> vecteurs : mots pondérés (TF-IDF),
#    puis 3 axes : mots souvent ensemble
tfidf = TfidfVectorizer().fit(docs)
lsa = TruncatedSVD(3, random_state=47)
E = lsa.fit_transform(tfidf.transform(docs))
E /= np.linalg.norm(E, axis=1, keepdims=True)

# 2. Similarité cosinus : produit scalaire de
#    vecteurs de longueur 1, entre -1 et 1
def plus_proches(question, k=2):
    q = lsa.transform(tfidf.transform([question]))
    q /= np.linalg.norm(q)
    sim = E @ q.ravel()
    for i in np.argsort(-sim)[:k]:
        print(f"  {sim[i]:.2f}  {docs[i]}")

print("« sécheresse et blé » :")
plus_proches("sécheresse et blé")
print("« maladie de la vigne » :")
plus_proches("maladie de la vigne")
print("« manque d'eau des céréales » :")
plus_proches("manque d'eau des céréales")
