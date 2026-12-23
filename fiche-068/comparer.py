"""Q4_0 contre Q8_0, mêmes questions."""
import json
from textwrap import fill
from demander import demander
from serveur import GGUF, memoire, servir, vitesse

N = 751.63e6  # paramètres (journal de llama.cpp)
Q = ["Quelle est la capitale de l'Australie ?",
     "Combien de jours a une année bissextile ?"]
EXTRAIT = ("Extrais en JSON (clés espece, n, date "
           "AAAA-MM-JJ) : « Le 12 mars 2026, 48 "
           "échantillons de Vitis vinifera ont "
           "été séquencés. »")

def ligne(texte):  # 50 caractères au plus
    print(fill(texte, 50, subsequent_indent="    ",
               break_on_hyphens=False))

for quant, bits in [("Q4_0", 4.5), ("Q8_0", 8.5)]:
    f = GGUF / f"Qwen3-0.6B-{quant}.gguf"
    with servir(f) as pid:  # llama-server, 8868
        reps = [demander(q + " Une phrase.")
                for q in Q]
        brut = demander(EXTRAIT)
        js = demander(EXTRAIT, contraint=True)
        go = memoire(pid)  # pic, en Go
    print(f"{quant} : {bits} bits/poids, règle "
          f"{N * bits / 8 / 1e6:.0f} Mo, fichier "
          f"{f.stat().st_size / 1e6:.0f} Mo")
    v = round(vitesse(f), -1)  # à 10 près
    print(f"  pic de mémoire {go:.1f} Go, "
          f"≈ {v:.0f} tokens/s")
    for texte in reps:
        ligne("  - " + texte)
    print("  - JSON brut :", repr(brut[:8]), "…")
    ligne(f"  - contraint : {json.loads(js)}")
