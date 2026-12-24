"""Valide avec Releve (valider.py) les vraies réponses de Claude
enregistrées par appeler_claude.sh (non imprimé ; écrit
sortie_reelle.txt). Le texte brut est validé tel quel, sans retouche."""
import json
import textwrap
from pathlib import Path

from valider import Releve, ValidationError

TITRES = {"appel1": "note P12, schéma d'api.py",
          "incomplete": "note P7 (orge, sans date), même schéma",
          "consigne": "note P12, champs dans le prompt, sans schéma"}
for cible, titre in TITRES.items():
    R = sorted(Path("reponses").glob(f"{cible}_*.json"))
    print(f"{titre} ({len(R)} appel{'s' * (len(R) > 1)}) :")
    for f in R:
        rep = json.loads(f.read_text("utf-8"))["reponse"]
        texte = rep if isinstance(rep, str) else json.dumps(
            rep, ensure_ascii=False)
        try:
            r = Releve.model_validate_json(texte)
            ligne = " ".join(map(str, ("  OK    ", r.parcelle,
                r.culture, r.jour, r.rendement, r.maladies)))
            print(textwrap.fill(ligne, 52, subsequent_indent=" " * 9))
        except ValidationError as e:
            for err in e.errors():
                champ = ".".join(map(str, err["loc"]))
                print("  REFUS ", champ or "(texte)", ":",
                      err["type"])
