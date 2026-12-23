"""Lance llama-server (llama.cpp) sur un fichier GGUF et mesure
le pic de mémoire vive du processus (module importé par
comparer.py ; dans le dépôt du code du livre)."""
import contextlib
import json
import os
import subprocess
import time
from pathlib import Path

import httpx

BIN = Path(os.environ["LLAMA_BIN"])  # dossier de llama.cpp
GGUF = Path(os.environ["MODELES"])   # dossier des fichiers GGUF
SANTE = "http://127.0.0.1:{}/health"
# la commande citée dans le bandeau « En pratique »
OPTIONS = ["-t", "4", "-c", "4096", "--reasoning", "off"]


@contextlib.contextmanager
def servir(fichier, port=8868):
    """Démarre le serveur, attend qu'il réponde « ok », donne
    son numéro de processus, puis l'arrête en sortant du bloc."""
    p = subprocess.Popen(
        [BIN / "llama-server", "-m", fichier,
         "--port", str(port), *OPTIONS],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(600):
            try:
                if httpx.get(SANTE.format(port)).status_code == 200:
                    break
            except httpx.TransportError:
                pass
            if p.poll() is not None:
                raise RuntimeError("llama-server s'est arrêté")
            time.sleep(0.5)
        else:
            raise RuntimeError("llama-server pas prêt après 300 s")
        yield p.pid
    finally:
        p.terminate()
        p.wait()


def memoire(pid):
    """Pic de mémoire vive (VmHWM, en kio) converti en Go."""
    with open(f"/proc/{pid}/status") as f:
        for ligne in f:
            if ligne.startswith("VmHWM"):
                return int(ligne.split()[1]) * 1024 / 1e9


def vitesse(fichier):
    """Tokens générés par seconde : llama-bench, 64 tokens,
    4 cœurs, meilleure de 5 répétitions (la machine est
    partagée : la moyenne varie trop d'un essai à l'autre)."""
    r = subprocess.run(
        [BIN / "llama-bench", "-m", fichier, "-t", "4",
         "-p", "0", "-n", "64", "-r", "5", "-o", "json"],
        capture_output=True, text=True, check=True)
    return max(json.loads(r.stdout)[0]["samples_ts"])
