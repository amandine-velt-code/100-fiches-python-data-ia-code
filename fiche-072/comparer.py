from pathlib import Path

from sklearn.feature_extraction.text import (
    TfidfVectorizer)

from decouper import fixe, phrases, titres

texte = Path("protocole_v2.md").read_text("utf-8")

# question : fait que doit contenir le morceau
QUESTIONS = {
    "à quelle vitesse centrifuger": "12 000 g",
    "dans quoi reprendre le culot": "50 µL",
    "quel rapport pour un ADN pur": "1,8 et 2,0",
    "où conserver les extraits": "−20 °C",
    "quels gants porter": "nitrile",
    "à quelle température incuber": "65 °C"}


def en_tete(morceaux):  # réponses dans le 1er
    tfidf = TfidfVectorizer(stop_words=["de", "le"])
    vect = tfidf.fit_transform(morceaux)  # fiche 71
    quest = tfidf.transform(list(QUESTIONS))
    sim = (vect @ quest.T).toarray()  # cosinus
    premier = sim.argmax(axis=0)  # par question
    faits = QUESTIONS.values()
    return sum(fait in morceaux[j]
               for fait, j in zip(faits, premier))


DECOUPAGES = {
    "fixe": fixe,
    "phrases": phrases,
    "fixe + 30": lambda t, n: fixe(t, n, 30)}
TAILLES = range(100, 320, 10)  # 22 tailles

for nom, decouper in DECOUPAGES.items():
    bons = en_tete(decouper(texte, 180))
    rates = sum(en_tete(decouper(texte, n)) < 6
                for n in TAILLES)
    print(f"{nom:9} {bons}/6 | {rates:2}/22 ratent")

print(f"titres    {en_tete(titres(texte))}/6")
