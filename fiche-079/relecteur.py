import json
from commun import llm, bilan, AVIS
from donnees import NOTES

REDIGER = ("Résume la note pour la lettre de la "
           "plateforme, en 40 mots au plus.")
JUGER = ("Juge ce résumé : exact, clair, 40 mots"
         " au plus. JSON : ok, remarque.")

note = consigne = NOTES[0]
for tour in range(1, 4):  # borne : 3 tours
    texte = llm(REDIGER, consigne)
    avis = json.loads(  # le juge relit tout
        llm(JUGER, f"{note}\n{texte}", AVIS))
    mots = len(texte.split())  # vérifié en code
    print(f"tour {tour} : {mots} mots, juge :",
          avis["ok"])
    if avis["ok"] and mots <= 40:
        break
    remarque = (f"{mots} mots > 40" if avis["ok"]
                else avis["remarque"])  # indulgent
    consigne = f"{texte}\nÀ corriger : {remarque}"
else:  # jamais de break : aucun tour valide
    print("3 tours sans succès : à relire")

bilan("Relecteur")
