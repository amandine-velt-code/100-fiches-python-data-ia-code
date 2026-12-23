from datetime import date
from typing import Literal

from pydantic import (
    BaseModel, ConfigDict, Field, ValidationError)

# 1. Le schéma : ce qu'on attend, champ par champ
class Releve(BaseModel):  # un champ par ligne
    model_config = ConfigDict(extra="forbid")
    parcelle: str
    culture: Literal["blé", "maïs", "vigne"]
    jour: date                   # AAAA-MM-JJ
    rendement: float = Field(ge=0, le=25)  # t/ha
    maladies: list[str] = []     # facultatif

# 2. Quatre réponses possibles d'un LLM
REPONSES = [
    '{"parcelle": "P12", "culture": "blé",'
    ' "jour": "2026-07-08", "rendement": 7.4}',
    '{"parcelle": "P7", "culture": "orge",'
    ' "jour": "2026-07-10", "rendement": 6.1}',
    '{"parcelle": "P3", "culture": "maïs",'
    ' "jour": "10/09/2026", "rendement": 74}',
    'Voici le JSON : {"parcelle": "P9"}',
]

# 3. Valider chacune (ignoré si api.py importe)
if __name__ == "__main__":
    schema = Releve.model_json_schema()
    print("requis :", schema["required"])
    for texte in REPONSES:
        try:
            r = Releve.model_validate_json(texte)
            print("OK    ", r.parcelle, r.culture,
                  r.jour, r.rendement)
        except ValidationError as e:
            for err in e.errors():
                lieu = err["loc"]  # champ fautif
                champ = ".".join(map(str, lieu))
                print("REFUS ", champ or "(texte)",
                      ":", err["type"])
