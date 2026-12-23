from sentence_transformers import (
    SentenceTransformer)

# Multilingue : 470 Mo, téléchargé une fois
nom = ("sentence-transformers/"
       "paraphrase-multilingual-MiniLM-L12-v2")
m = SentenceTransformer(nom)
q = "les céréales manquent d'eau"
docs = ["le blé souffre de la sécheresse",
        "l'eau de pluie favorise le mildiou",
        "le mildiou attaque la vigne"]
# Vecteurs de longueur 1 : produit = cosinus
E = m.encode([q] + docs, normalize_embeddings=True)
for d, s in zip(docs, E[1:] @ E[0]):
    print(f"{s:.2f}  {d}")
