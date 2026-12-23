import json, logging
from typing import Literal
import pandas as pd
from pydantic import (BaseModel, Field,
                      ValidationError)
from charger import charger
from http_json import lancer  # plomberie HTTP

modele, meta = charger()
logging.basicConfig(
    filename="predictions.log", level=logging.INFO,
    format="%(asctime)s %(message)s")

class Plant(BaseModel):        # schéma d'entrée
    humidite: float = Field(ge=0, le=100)
    temp: float = Field(ge=-10, le=50)
    cepage: Literal["merlot", "syrah", "pinot"]

def predire(corps):            # corps JSON reçu
    try:
        x = Plant.model_validate_json(corps)
    except ValidationError as e:
        return 422, [(*d["loc"], d["msg"])
                     for d in e.errors()]
    x = x.model_dump()
    p = modele.predict_proba(pd.DataFrame([x]))
    r = {"proba": round(p[0, 1], 3),
         "modele": meta["sha256"][:8]}
    logging.info(json.dumps(x | r))  # fusionnés
    return 200, r

lancer(predire, port=8861)
