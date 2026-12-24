import json, re
from commun import llm, bilan, FAITS
from donnees import NOTES

EXTRAIRE = ("Extrais de la note un JSON avec "
            "run, echantillons, cause.")
REDIGER = "Rédige un message d'une phrase."

for note in NOTES:
    # 1. extraire les faits, au format imposé
    faits = json.loads(llm(EXTRAIRE, note, FAITS))

    # 2. la porte (code) : nombre lu dans la note ?
    nombre = str(faits["echantillons"])
    if nombre not in re.findall(r"\d+", note):
        print(faits["run"], "-> porte fermée :",
              nombre, "absent de la note")
        continue  # pas de 2e appel

    # 3. rédiger à partir des faits vérifiés
    texte = json.dumps(faits, ensure_ascii=False)
    print(faits["run"], "->", llm(REDIGER, texte))

bilan("Chaîne")
