"""Vérifications de la fiche 61 (non imprimé). À lancer après sauver.py,
dans le même dossier. Contrôle les affirmations du texte :
1. scikit-learn émet InconsistentVersionWarning si la version inscrite
   dans le fichier diffère de la version installée ;
2. charger() refuse un fichier modifié d'un seul octet ;
3. dépickler exécute du code (objet inoffensif) ;
4. un cépage inconnu est prédit sans erreur par le pipeline ;
5. bruit du PSI sur des lots stables de 500 plants (référence 2000) ;
   le seuil d'alerte (0,25) n'est jamais franchi par un lot stable.
"""
import ast
import pickle
import shutil
import warnings
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.exceptions import InconsistentVersionWarning

from charger import charger

# psi() tel qu'imprimé, sans lancer le reste de surveiller.py
arbre = ast.parse(Path("surveiller.py").read_text("utf-8"))
f = [n for n in arbre.body if getattr(n, "name", "") == "psi"]
ns = {"np": np}
exec(compile(ast.Module(f, []), "surveiller.py", "exec"), ns)
psi = ns["psi"]

# 1. version différente inscrite dans le pickle
octets = Path("modele.joblib").read_bytes()
assert octets.count(b"1.10.0") >= 1
Path("autre.joblib").write_bytes(octets.replace(b"1.10.0", b"1.09.9"))
with warnings.catch_warnings():
    warnings.simplefilter("error", InconsistentVersionWarning)
    try:
        joblib.load("autre.joblib")
        raise SystemExit("pas d'avertissement")
    except InconsistentVersionWarning as w:
        assert w.original_sklearn_version == "1.09.9"
print("1. InconsistentVersionWarning : oui")

# 2. un octet modifié
shutil.copy("modele.json", "abime.json")
b = bytearray(octets)
b[-20] ^= 1
Path("abime.joblib").write_bytes(bytes(b))
try:
    charger("abime")
    raise SystemExit("non refusé")
except RuntimeError as e:
    assert str(e) == "fichier modifié"
print("2. octet modifié refusé : oui")


# 3. un pickle exécute du code au chargement
class Piege:
    def __reduce__(self):
        return (print, ("3. code exécuté au chargement",))


pickle.loads(pickle.dumps(Piege()))

# 4. un cépage inconnu passe sans erreur (handle_unknown="ignore")
modele, meta = charger()
g = pd.DataFrame([{"humidite": 82, "temp": 25, "cepage": "gamay"}])
print(f"4. gamay prédit sans erreur : {modele.predict_proba(g)[0, 1]:.3f}")

# 5. PSI de lots stables : 1000 tirages de 500 dans la loi simulée
rng = np.random.default_rng(1)
ref = pd.read_csv("vigne_2025.csv")["humidite"]
v = [psi(ref, rng.normal(70, 10, 500).clip(20, 100).round(1))
     for _ in range(1000)]
print(f"5. PSI stable : moyenne {np.mean(v):.3f}, "
      f"q99 {np.quantile(v, 0.99):.3f}, max {max(v):.3f}")
assert max(v) < 0.25
