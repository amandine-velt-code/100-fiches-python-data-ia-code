import re

from sklearn.feature_extraction.text import (
    TfidfVectorizer)

# 1. Les documents, rangés par source
DOCS = {
    "ble.txt": "Le blé tendre se sème en octobre."
    " La septoriose est due à un champignon."
    " On la traite au printemps si les pluies"
    " sont fréquentes.",
    "vigne.txt": "Le mildiou de la vigne progresse"
    " après la pluie. On surveille les feuilles"
    " dès le débourrement. On traite selon le"
    " modèle de risque.",
    "sol.txt": "Un sol tassé retient mal l'eau."
    " La conductivité électrique mesure les sels"
    " dissous. Elle se mesure au printemps.",
}

# 2. Découper : 2 phrases par morceau, la 2e
#    reprise dans le morceau suivant (recouvrement)
def decouper(texte, n=2):
    phrases = re.split(r"(?<=\.)\s+", texte)
    return [" ".join(phrases[i:i + n])
            for i in range(len(phrases) - n + 1)]

morceaux = [(src, m) for src, t in DOCS.items()
            for m in decouper(t)]

# 3. Indexer : un vecteur par morceau (TF-IDF ici ;
#    en vrai, un modèle d'embeddings, fiche 65)
VIDES = ["le", "la", "les", "de", "du", "un", "on",
         "en", "se", "si", "que", "quand"]
tfidf = TfidfVectorizer(stop_words=VIDES)
M = tfidf.fit_transform([m for _, m in morceaux])

# 4. Chercher les k morceaux les plus proches,
#    en écartant les scores trop faibles
def chercher(question, k=2, seuil=0.05):
    # transform : mots appris par fit_transform
    q = tfidf.transform([question])
    sim = (M @ q.T).toarray().ravel()  # cosinus
    ordre = sim.argsort()[::-1][:k]  # k meilleurs
    return [(round(sim[i], 2), *morceaux[i])
            for i in ordre if sim[i] > seuil]
