"""Mise en forme de la sortie de comparer.py (fiche 68) : règle de
calcul de la mémoire, taille du fichier, réponses repliées à 50
caractères."""
import json
from textwrap import fill

N = 751.63e6                        # paramètres (journal de llama.cpp)
BITS = {"Q4_0": 4.5, "Q8_0": 8.5}   # bits par poids, échelles comprises


def ligne(texte):  # 50 caractères au plus
    print(fill(texte, 50, subsequent_indent="    ",
               break_on_hyphens=False))


def afficher(quant, modele, pic_go, debit, reponses, brut, en_json):
    bits = BITS[quant]
    print(f"{quant} : {bits} bits/poids, règle "
          f"{N * bits / 8 / 1e6:.0f} Mo, fichier "
          f"{modele.stat().st_size / 1e6:.0f} Mo")
    print(f"  pic de mémoire {pic_go:.1f} Go, "
          f"≈ {round(debit, -1):.0f} tokens/s")   # à 10 près
    for texte in reponses:
        ligne("  - " + texte)
    print("  - JSON brut :", repr(brut[:8]), "…")
    ligne(f"  - contraint : {json.loads(en_json)}")
