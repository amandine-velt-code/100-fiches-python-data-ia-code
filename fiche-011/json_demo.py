import json
from pathlib import Path

meta = {"projet": "essai blé", "annee": 2026,
        "parcelles": ["P01", "P02"],
        "irrigation": None}

chemin = Path("resultats") / "meta.json"
chemin.parent.mkdir(exist_ok=True)
# indent : lisible ; ensure_ascii=False : accents
texte = json.dumps(meta, indent=2,
                   ensure_ascii=False)
chemin.write_text(texte, encoding="utf-8")
print(texte)

# Relire : on retrouve un dictionnaire Python
with open(chemin, encoding="utf-8") as f:
    relu = json.load(f)
print(relu == meta, relu["parcelles"][0])  # True
