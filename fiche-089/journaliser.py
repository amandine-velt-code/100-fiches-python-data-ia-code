import csv
import hashlib
import subprocess
import warnings
from datetime import date
from pathlib import Path

def git(*args):  # erreur si pas de dépôt Git
    r = subprocess.run(["git", *args], text=True,
                       capture_output=True,
                       check=True)
    return r.stdout.strip()

def journaliser(outil, objectif, decision,
        verification,
        donnees="donnees/brutes/souris.csv"):
    # Ajoute une ligne à journal.csv
    # Identifiant court du dernier commit Git
    commit = git("rev-parse", "--short", "HEAD")
    # Modifié depuis le commit ? on prévient
    if git("status", "--porcelain", "-uno", "--",
           ".", ":!journal.csv"):
        warnings.warn("fichiers non commités")
    # Empreinte SHA-256 : change si un octet change
    with open(donnees, "rb") as f:
        sha = hashlib.file_digest(f, "sha256")
    neuf = not Path("journal.csv").exists()
    with open("journal.csv", "a", newline="",
              encoding="utf-8") as f:
        # Tout entre guillemets, comme R
        w = csv.writer(f, quoting=csv.QUOTE_ALL,
                       lineterminator="\n")
        if neuf:  # en-tête
            w.writerow(["date", "outil", "objectif",
                        "decision", "verification",
                        "commit", "empreinte"])
        jour = date.today().isoformat()
        w.writerow([jour, outil, objectif, decision,
                    verification, commit,
                    sha.hexdigest()[:12]])
