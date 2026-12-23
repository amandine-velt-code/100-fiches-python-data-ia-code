import json, platform
from datetime import date
from pathlib import Path
import joblib, numpy, scipy, sklearn
from charger import charger, empreinte
from entrainer import DONNEES, X_test, auc, modele

joblib.dump(modele, "modele.joblib")
meta = {                      # la fiche d'identité
    "date": date.today().isoformat(),
    "python": platform.python_version(),
    "versions": {m.__name__: m.__version__ for m in
                 (sklearn, numpy, scipy, joblib)},
    "donnees": DONNEES, "graine": 0,
    "sha256_donnees": empreinte(DONNEES),
    "colonnes": list(X_test.columns),
    "auc_test": round(auc, 3),
    "sha256": empreinte("modele.joblib")}
Path("modele.json").write_text(json.dumps(meta))

m2, _ = charger()             # recharger, comparer
egal = (m2.predict_proba(X_test)
        == modele.predict_proba(X_test)).all()
print("AUC test :", meta["auc_test"],
      "; mêmes prédictions :", egal)
sklearn.__version__ = "1.11.0"  # simule une MAJ
try:
    charger()
except RuntimeError as e:
    print("refusé :", e)
