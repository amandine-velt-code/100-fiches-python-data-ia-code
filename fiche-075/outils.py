# 1. Les outils : des fonctions Python ordinaires
RENDEMENTS = {"P12": 7.4, "P7": 6.1, "P3": 8.0}

def rendement(parcelle):
    return RENDEMENTS[parcelle]  # sinon KeyError

def moyenne():
    total = sum(RENDEMENTS.values())
    return round(total / len(RENDEMENTS), 2)

FONCTIONS = {"rendement": rendement,
             "moyenne": moyenne}

# 2. Leur fiche d'identité pour le modèle
def outil(nom, description, props):
    schema = {"type": "object", "properties": props,
              "required": list(props),
              "additionalProperties": False}
    return {"name": nom, "description": description,
            "input_schema": schema,
            "strict": True}  # arguments conformes

OUTILS = [
    outil("rendement", "Rendement (t/ha) d'une"
          " parcelle, ex. P12.",
          {"parcelle": {"type": "string"}}),
    outil("moyenne", "Rendement moyen (t/ha)"
          " de toutes les parcelles.", {}),
]
