import csv
from pathlib import Path

chemin = Path("resultats") / "2026" / "releves.csv"

# Écrire un CSV avec ; comme délimiteur
lignes = [
    {"code": "P01", "espece": "blé", "h": 42.5},
    {"code": "P02", "espece": "orge", "h": 38.0},
]
colonnes = ["code", "espece", "h"]
with open(chemin, "w", newline="",
          encoding="utf-8") as f:
    ecr = csv.DictWriter(f, fieldnames=colonnes,
                         delimiter=";")
    ecr.writeheader()      # noms des colonnes
    ecr.writerows(lignes)  # une ligne par dict

# Le fichier écrit, tel quel
print(chemin.read_text(encoding="utf-8"))

# Relire : chaque ligne devient un dictionnaire
with open(chemin, newline="",
          encoding="utf-8") as f:
    for ligne in csv.DictReader(f, delimiter=";"):
        h = float(ligne["h"])  # texte -> nombre
        print(ligne["code"], ligne["espece"], h + 1)
