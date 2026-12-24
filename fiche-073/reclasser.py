import json
from pathlib import Path
from donnees import TXT, mesurer
from hybride import CLASSEMENTS

CONSIGNE = ("Classe les extraits du plus utile au"
            " moins utile pour répondre à la"
            " question. Ne réponds pas à la"
            " question. Rends chaque identifiant"
            " une fois.")

CAND = {i: cl[:10]  # 10 premiers de la fusion RRF
        for i, cl in CLASSEMENTS["RRF"].items()}

def demande(question, cand):  # message, schéma
    msg = "\n".join([f"Question : {question}"] + [
        f"[{i}] {TXT[i]}" for i in cand])
    ordre = {"type": "array", "items": {
        "type": "string", "enum": cand}}
    return msg, {"type": "object",
                 "properties": {"ordre": ordre},
                 "required": ["ordre"],
                 "additionalProperties": False}

def reponse(cible):  # réponse enregistrée
    f = Path("reponses") / f"{cible}.json"
    return json.loads(f.read_text("utf-8"))

if __name__ == "__main__":
    reclasses = {i: reponse(f"{i}-rrf")["reponse"]
                 ["ordre"] for i in CAND}
    print("              R@1  R@3  MRR")
    for nom, cl in [("RRF seule", CAND),
                    ("RRF + Claude", reclasses)]:
        print(f"{nom:13}", *(f"{x:.2f}"
              for x in mesurer(cl)))
