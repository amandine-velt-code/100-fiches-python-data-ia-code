from pathlib import Path

base = Path("resultats")
# glob : dans ce dossier seulement
print(sorted(base.glob("*.csv")))
# rglob : aussi dans tous les sous-dossiers
for p in sorted(base.rglob("*.csv")):
    print(p)
