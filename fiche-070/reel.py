"""Rejoue auprès du VRAI Claude la requête que api.py envoie au faux
serveur, et enregistre la réponse. Non imprimé dans la fiche ; Python
standard seulement (tourne sur l'hôte et dans l'image).

La requête n'est pas réécrite à la main : le faux serveur la note
telle que le SDK l'a construite (variable REQUETES, voir
lancer_api.sh). On en tire le message et le schéma JSON (celui que
parse a tiré de Releve, bornes déplacées en description), passé à
claude -p --json-schema. Ce que claude -p ne transmet pas : model
(Claude Opus 5.5 au lieu de 5.6) et max_tokens.

Cibles : appel1 = la requête d'api.py ; deux variantes, construites
à partir d'elle (seule la note ou le schéma change) :
  incomplete : une note sans date, d'une culture hors liste (orge) ;
  consigne   : sans schéma imposé, les champs décrits dans le prompt.

  python3 reel.py cibles REQUETES            # une cible par ligne
  python3 reel.py systeme|message|schema CIBLE REQUETES
  python3 reel.py enregistrer CIBLE VERSION REQUETES < brut > sortie
"""
import copy
import datetime
import hashlib
import json
import sys
from pathlib import Path

NOTE = ("Parcelle P12, blé, récolté le 8 juillet"
        " 2026 : 7,4 t/ha, un peu de septoriose.")
AUTRE = "Parcelle P7 : orge, 6,1 t/ha, pas de maladie vue."
CHAMPS = ("Extrais le relevé en JSON, avec les champs parcelle, "
          "culture (blé, maïs ou vigne), jour (AAAA-MM-JJ), "
          "rendement (t/ha) et maladies (liste) : ")


def requetes(f):
    """Requête(s) reçue(s), sans doublon, plus les deux variantes."""
    vu, out = set(), {}
    for l in Path(f).read_text("utf-8").splitlines():
        if l not in vu:
            vu.add(l)
            out[f"appel{len(out) + 1}"] = json.loads(l)
    assert len(out) == 1, list(out)
    base = out["appel1"]
    m = base["messages"][0]["content"]
    assert m == "Extrais le relevé : " + NOTE, m
    inc = copy.deepcopy(base)
    inc["messages"][0]["content"] = m.replace(NOTE, AUTRE)
    out["incomplete"] = inc
    con = copy.deepcopy(base)
    del con["output_config"]
    con["messages"][0]["content"] = CHAMPS + NOTE
    out["consigne"] = con
    return out


def prompt(corps):
    s = corps.get("system", "")
    if isinstance(s, list):
        s = "\n".join(b["text"] for b in s)
    m = corps["messages"]
    assert len(m) == 1 and m[0]["role"] == "user", m
    sch = corps.get("output_config", {}).get("format", {}).get("schema")
    # tel qu'envoyé : bash retire les fins de ligne finales
    return {"systeme": s.rstrip("\n"),
            "message": m[0]["content"].rstrip("\n"),
            "schema": sch}


def empreinte(p):
    tout = json.dumps(p, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def enregistrer(cible, version, f):
    p = prompt(requetes(f)[cible])
    brut = json.load(sys.stdin)
    cle = "structured_output" if p["schema"] else "result"
    if brut.get("is_error") or cle not in brut:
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
        "reponse": brut[cle],
    }
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "cibles":
        print("\n".join(requetes(a[1])))
    elif a[0] in ("systeme", "message"):
        print(prompt(requetes(a[2])[a[1]])[a[0]])
    elif a[0] == "schema":
        s = prompt(requetes(a[2])[a[1]])["schema"]
        print(json.dumps(s, ensure_ascii=False) if s else "")
    elif a[0] == "enregistrer":
        enregistrer(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
