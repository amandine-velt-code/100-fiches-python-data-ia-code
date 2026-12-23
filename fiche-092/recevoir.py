"""Côté destinataire (non imprimé) : on
télécharge par lien le catalogue et deux
fichiers, puis on vérifie leurs empreintes."""
import hashlib
import sys

import httpx

URL = sys.argv[1]  # ex. http://127.0.0.1:8892
cat = httpx.get(f"{URL}/catalogue.json").json()
attendu = {e["fichier"]: e["sha256"]
           for e in cat["fichiers"]}
for nom in ["eau/2026-01.parquet",
            "eau/2026-03.parquet"]:
    r = httpx.get(f"{URL}/{nom}")
    r.raise_for_status()  # erreur si 404, 403…
    h = hashlib.sha256(r.content).hexdigest()
    ok = "OK" if h == attendu[nom] else "DIFFÉRENT"
    print(nom, len(r.content), "octets :", ok)
