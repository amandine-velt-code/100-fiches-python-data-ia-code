from pathlib import Path
from sklearn.feature_extraction.text import (
    TfidfVectorizer)
from decouper import fixe, phrases, titres
T = Path("protocole_v2.md").read_text("utf-8")
# question : fait que doit contenir le morceau
QR = {"à quelle vitesse centrifuger": "12 000 g",
      "dans quoi reprendre le culot": "50 µL",
      "quel rapport pour un ADN pur": "1,8 et 2,0",
      "où conserver les extraits": "−20 °C",
      "quels gants porter": "nitrile",
      "à quelle température incuber": "65 °C"}

def en_tete(m):  # réponses dans le 1er morceau
    v = TfidfVectorizer(stop_words=["de", "le"])
    M = v.fit_transform(m)  # TF-IDF (fiche 71)
    sim = M @ v.transform(list(QR)).T  # cosinus
    i = sim.toarray().argmax(axis=0)  # le 1er
    return sum(f in m[j]
               for f, j in zip(QR.values(), i))

S = {"fixe": fixe, "phrases": phrases,
     "fixe + 30": lambda t, n: fixe(t, n, 30)}
for nom, f in S.items():  # à 180, puis 22 tailles
    rates = sum(en_tete(f(T, n)) < 6
                for n in range(100, 320, 10))
    k = en_tete(f(T, 180))
    print(f"{nom:9} {k}/6 | {rates:2}/22 ratent")
print(f"titres    {en_tete(titres(T))}/6")
