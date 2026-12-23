import json, re
from commun import llm, bilan, FAITS
from donnees import NOTES
EXTRAIRE = ("Extrais de la note un JSON avec "
            "run, echantillons, cause.")
REDIGER = "Rédige un message d'une phrase."
for note in NOTES:
    faits = json.loads(llm(EXTRAIRE, note, FAITS))
    n = str(faits["echantillons"])  # porte :
    if n not in re.findall(r"\d+", note):
        print(faits["run"], "-> porte fermée :",
              n, "absent de la note")
        continue  # pas de 2e appel
    texte = json.dumps(faits, ensure_ascii=False)
    print(faits["run"], "->", llm(REDIGER, texte))
bilan("Chaîne")
