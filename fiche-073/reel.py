"""Fiche 73 (dans le dépôt du code du livre) : outils de appeler_claude.sh pour envoyer au
VRAI Claude les requêtes de reclassement écrites par preparer.py, et
enregistrer ses réponses. Python standard seulement (tourne sur l'hôte
et dans l'image). Cible : q1-rrf, q1-inv, ..., q14-inv.

  python3 reel.py cibles REQUETES            # une cible par ligne
  python3 reel.py systeme|message|schema CIBLE REQUETES
  python3 reel.py enregistrer CIBLE VERSION REQUETES < brut > sortie
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path


def requetes(f):
    """Requêtes écrites par preparer.py, indexées par leur cible."""
    out = {}
    for ligne in Path(f).read_text("utf-8").splitlines():
        r = json.loads(ligne)
        out[r["cible"]] = {k: r[k] for k in ("systeme", "message",
                                             "schema")}
    return out


def empreinte(p):
    tout = json.dumps(p, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def enregistrer(cible, version, f):
    p = requetes(f)[cible]
    brut = json.load(sys.stdin)
    if brut.get("is_error") or "structured_output" not in brut:
        sys.exit(f"échec de l'appel : {brut.get('subtype')}")
    u = brut["usage"]
    sortie = {
        "date": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "outil": f"claude -p (Claude Code {version}), sans outils",
        "modele": list(brut["modelUsage"]),
        "session_id": brut["session_id"],
        "cout_usd": brut["total_cost_usd"],
        "duree_ms": brut.get("duration_api_ms"),
        "tokens": {k: u[k] for k in (
            "input_tokens", "cache_creation_input_tokens",
            "cache_read_input_tokens", "output_tokens")},
        "cible": cible,
        "empreinte_prompt": empreinte(p),
        "prompt": p,
        "reponse": brut["structured_output"],
    }
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "cibles":
        print("\n".join(requetes(a[1])))
    elif a[0] in ("systeme", "message"):
        print(requetes(a[2])[a[1]][a[0]])
    elif a[0] == "schema":
        print(json.dumps(requetes(a[2])[a[1]]["schema"],
                         ensure_ascii=False))
    elif a[0] == "enregistrer":
        enregistrer(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
