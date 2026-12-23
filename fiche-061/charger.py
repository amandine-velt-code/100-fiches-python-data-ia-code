import hashlib, json
from pathlib import Path
import joblib, sklearn

def empreinte(f):  # SHA-256 du contenu
    octets = Path(f).read_bytes()
    return hashlib.sha256(octets).hexdigest()

def charger(nom="modele"):
    texte = Path(f"{nom}.json").read_text("utf-8")
    meta = json.loads(texte)    # n'exécute rien
    v = meta["versions"]["sklearn"]
    if v != sklearn.__version__:
        raise RuntimeError(f"version {v}, ici "
                           + sklearn.__version__)
    if empreinte(f"{nom}.joblib") != meta["sha256"]:
        raise RuntimeError("fichier modifié")
    return joblib.load(f"{nom}.joblib"), meta
