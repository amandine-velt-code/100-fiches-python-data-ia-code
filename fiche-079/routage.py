from commun import llm, bilan
from donnees import DEMANDES
ROUTEUR = ("Classe la demande : devis, incident "
           "ou résultats. Réponds d'un seul mot.")
SPECIALISTES = {  # un prompt par catégorie
    "devis": "Tu chiffres les séquençages.",
    "incident": "Tu suis les runs en échec.",
    "résultats": "Tu expliques les résultats."}

for demande in DEMANDES:
    cat = llm(ROUTEUR, demande).strip(" .").lower()
    if cat not in SPECIALISTES:  # hors liste
        print(f"'{cat}' -> transmis à un humain")
    else:
        rep = llm(SPECIALISTES[cat], demande)
        print(f"{cat} -> {rep}")
bilan("Routage")
