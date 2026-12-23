# Contrôler deux affirmations d'une IA
import pandas as pd

# 1. Les fonctions qu'elle cite existent-elles ?
for nom in ["read_excel", "read_xlsx"]:
    print(f"pd.{nom} existe : {hasattr(pd, nom)}")

# 2. Ses citations sont-elles dans la source ?
def normaliser(texte):
    # minuscules, apostrophe droite, espaces simples
    texte = texte.lower().replace("’", "'")
    # split coupe aussi aux sauts de ligne
    return " ".join(texte.split())

with open("source.txt", encoding="utf-8") as f:
    source = normaliser(f.read())

citations = [
    "le rendement moyen a augmenté de 8 %",
    "le rendement moyen a augmenté de 12 %",
]
for c in citations:
    print(f"« {c} » : {normaliser(c) in source}")
