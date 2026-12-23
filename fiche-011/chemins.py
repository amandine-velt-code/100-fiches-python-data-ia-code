from pathlib import Path

# / assemble les morceaux du chemin
dossier = Path("resultats") / "2026"
dossier.mkdir(parents=True, exist_ok=True)
chemin = dossier / "releves.csv"
print(chemin)
print(chemin.name, chemin.stem, chemin.suffix)
