"""Certificat de reproduction : compare les résultats
aux empreintes de référence (reference.txt).
Le verdict porte sur les chiffres. La figure n'est
identique au pixel près que dans le même
environnement (rendu des polices, bibliothèques du
système) : elle est comparée, mais hors verdict.
--figer : écrit reference.txt (au dépôt de la thèse)."""
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import pandas as pd
from empreintes import empreinte

RES = Path("resultats")
CHIFFRES = ["mesures.csv", "chiffres.csv"]
FIGURE = "figure1.png"
SUIVIS = CHIFFRES + [FIGURE]
REF = Path("reference.txt")


def sortie(*cmd):
    return subprocess.run(cmd, capture_output=True,
                          text=True, check=True).stdout


emp = {f: empreinte(RES / f) for f in SUIVIS}
if "--figer" in sys.argv:  # une fois, puis commit
    REF.write_text("".join(f"{e}  {f}\n"
                           for f, e in emp.items()))
    print("reference.txt écrit : à committer.")
    sys.exit(0)
ref = dict(reversed(l.split("  "))
           for l in REF.read_text().splitlines())
commit = sortie("git", "rev-parse", "HEAD").strip()
propre = sortie("git", "status", "--porcelain") == ""
r = sortie("Rscript", "--version").split()[3]
q = sortie("quarto", "--version").strip()
maintenant = datetime.now(timezone.utc)
print(f"Certificat de reproduction, "
      f"{maintenant:%Y-%m-%d %H:%M} UTC")
print(f"Code     : arbre Git "
      f"{'propre' if propre else 'MODIFIÉ'} ; SWHID :")
print(f"  swh:1:rev:{commit}")
# refait ici : le certificat ne croit personne
sortie("sha256sum", "--check", "--quiet",
       "donnees/SHA256SUMS")
nb = len(Path("donnees/SHA256SUMS").read_text()
         .splitlines())
print(f"Données  : {nb} fichiers bruts, SHA-256 conformes")
print(f"Python   : {sys.version.split()[0]} (pandas "
      f"{pd.__version__}, matplotlib "
      f"{matplotlib.__version__})")
print(f"R, Quarto: {r}, {q}")
ok = 0
for f in CHIFFRES:
    same = emp[f] == ref.get(f)
    ok += same
    print(f"  {f:<13}{'identique' if same else 'DIFFÉRENT'}")
fig = emp[FIGURE] == ref.get(FIGURE)
print(f"  {FIGURE:<13}"
      f"{'identique' if fig else 'différente'}"
      " (pixels, hors verdict)")
verdict = "REPRODUIT" if ok == len(CHIFFRES) and propre \
    else "NON REPRODUIT"
print(f"Verdict  : {verdict} (chiffres {ok}/{len(CHIFFRES)})")
sys.exit(0 if verdict == "REPRODUIT" else 1)
