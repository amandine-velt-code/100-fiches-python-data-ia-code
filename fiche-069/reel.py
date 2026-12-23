"""Rejoue auprès du VRAI Claude la requête que appel.py envoie au faux
serveur, et enregistre la réponse. Non imprimé dans la fiche ; Python
standard seulement (tourne sur l'hôte et dans l'image).

La requête n'est pas réécrite à la main : le faux serveur la note
telle que le SDK l'a construite (variable REQUETES, voir lancer.sh),
et ce script en tire le prompt système et le message. Ce que claude -p
ne transmet pas : model (Claude Opus 5.5 au lieu de 5.6), max_tokens,
cache_control (Claude Code gère seul son cache).

  python3 reel.py cibles REQUETES            # une cible par ligne
  python3 reel.py systeme|message CIBLE REQUETES
  python3 reel.py enregistrer CIBLE VERSION REQUETES < brut > sortie
"""
import datetime
import hashlib
import json
import sys
from pathlib import Path


def requetes(f):
    """Requêtes reçues, sans les doublons (nouvelle tentative du SDK
    après le 429 : même corps), indexées par cible."""
    vu, out = set(), {}
    for l in Path(f).read_text("utf-8").splitlines():
        if l in vu:
            continue
        vu.add(l)
        out[f"appel{len(out) + 1}"] = json.loads(l)
    return out


def prompt(corps):
    s = corps.get("system", "")
    if isinstance(s, list):  # blocs (cache_control ignoré)
        s = "\n".join(b["text"] for b in s)
    m = corps["messages"]
    assert len(m) == 1 and m[0]["role"] == "user", m
    # tel qu'envoyé : bash retire les fins de ligne finales
    return {"systeme": s.rstrip("\n"),
            "message": m[0]["content"].rstrip("\n")}


def empreinte(p):
    tout = json.dumps(p, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def enregistrer(cible, version, f):
    p = prompt(requetes(f)[cible])
    brut = json.load(sys.stdin)
    if brut.get("is_error") or "result" not in brut:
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
        "jetons": {k: u[k] for k in (
            "input_tokens", "cache_creation_input_tokens",
            "cache_read_input_tokens", "output_tokens")},
        "cible": cible,
        "empreinte_prompt": empreinte(p),
        "prompt": p,
        "reponse": brut["result"],
    }
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "cibles":
        print("\n".join(requetes(a[1])))
    elif a[0] in ("systeme", "message"):
        print(prompt(requetes(a[2])[a[1]])[a[0]])
    elif a[0] == "enregistrer":
        enregistrer(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
