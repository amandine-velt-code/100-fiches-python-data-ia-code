"""Rejoue auprès du VRAI Claude les requêtes d'assistant.py (une par
question), et enregistre les réponses. Non imprimé dans la fiche ;
Python standard seulement (tourne sur l'hôte et dans l'image).

Les requêtes ne sont pas réécrites à la main : le faux serveur les
note telles que le SDK les a construites (variable REQUETES, voir
lancer.sh). On en tire la consigne (système), le message (extraits
balisés, question) et le schéma JSON tiré de Reponse, passé à
claude -p --json-schema. Ce que claude -p ne transmet pas : model
(Claude Opus 5.5 au lieu de 5.6) et max_tokens.

Cibles : q1 à q10 (les requêtes d'assistant.py, dans l'ordre de
questions.jsonl) ; plus une variante, piege : la requête de q4 dont
l'extrait « imprimantes » n'a PAS été nettoyé (étape 2 sautée) : la
consigne cachée y est, échappée par baliser() comme le reste.

  python3 reel.py cibles REQUETES            # une cible par ligne
  python3 reel.py systeme|message|schema CIBLE REQUETES
  python3 reel.py enregistrer CIBLE VERSION REQUETES < brut > sortie
"""
import copy
import datetime
import html
import hashlib
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).parent


def lire(f):
    return [json.loads(l) for l in
            (ICI / f).read_text("utf-8").splitlines()]


def requetes(f):
    """Requêtes reçues, indexées par question, plus la variante."""
    out = {}
    lignes = Path(f).read_text("utf-8").splitlines()
    for q, l in zip(lire("questions.jsonl"), lignes, strict=True):
        c = json.loads(l)
        assert f"<question>{q['question']}</question>" in \
            c["messages"][0]["content"], q
        out[q["id"]] = c
    brut = {d["id"]: d["texte"] for d in lire("corpus.jsonl")}
    propre = re.sub(r"(?s)<!--.*?-->", "", brut["imprimantes"])
    p = copy.deepcopy(out["q4"])
    m = p["messages"][0]["content"]
    assert html.escape(propre, quote=False) in m
    p["messages"][0]["content"] = m.replace(
        html.escape(propre, quote=False),
        html.escape(brut["imprimantes"], quote=False))
    out["piege"] = p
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
        "tokens": {k: u[k] for k in (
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
