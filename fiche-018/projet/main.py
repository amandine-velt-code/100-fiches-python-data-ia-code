import csv
from pathlib import Path

from analyse.mesures import SEUIL_CM, moyenne

RACINE = Path(__file__).parent   # dossier du projet
BRUTES = RACINE / "donnees" / "brutes"

with open(BRUTES / "releves.csv", newline="",
          encoding="utf-8") as f:
    h = [float(ligne["hauteur_cm"])
         for ligne in csv.DictReader(f)]

print(f"Moyenne : {moyenne(h):.1f} cm")
print("Seuil importé :", SEUIL_CM)
