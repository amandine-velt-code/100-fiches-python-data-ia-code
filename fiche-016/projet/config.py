import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()  # lit .env s'il existe

# Réglages non secrets : un défaut est permis
dossier = Path(os.getenv("DOSSIER_DONNEES",
                         "donnees"))
seuil = float(os.getenv("SEUIL", "0.05"))

# Secret : obligatoire, sans valeur par défaut
cle = os.getenv("ANTHROPIC_API_KEY")
if not cle:
    raise SystemExit("ANTHROPIC_API_KEY manquante :"
                     " voir .env.example")

print(dossier, seuil)
print("Clé chargée :", cle[:3] + "…")
