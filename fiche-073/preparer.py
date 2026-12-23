"""Fiche 73 (dans le dépôt du code du livre) : écrit les requêtes de reclassement que
appeler_claude.sh enverra au vrai Claude, une par question et par sens
de présentation des candidats (ordre RRF, puis ordre inverse).

  python preparer.py reponses/requetes.jsonl
"""
import json
import sys

from donnees import Q
from reclasser import CAND, CONSIGNE, demande

SENS = {"rrf": 1, "inv": -1}  # ordre RRF, puis à l'envers

with open(sys.argv[1], "w", encoding="utf-8") as f:
    for q in Q:
        for s, pas in SENS.items():
            m, sch = demande(q["question"], CAND[q["id"]][::pas])
            f.write(json.dumps({"cible": f"{q['id']}-{s}",
                                "systeme": CONSIGNE, "message": m,
                                "schema": sch}, ensure_ascii=False) + "\n")
