"""Relais vers le VRAI Claude, sur l'hôte (non imprimé ; Python
standard seulement). Le code imprimé tourne dans l'image Docker contre
faux_serveur.py en mode RELAIS=<dossier> : pour chaque requête, le faux
serveur écrit <dossier>/attente/NN.json (consigne et texte, tels que le
SDK les a construits) et attend <dossier>/fait/NN.json. Ce relais
envoie chaque requête à claude -p (Claude Code, sans outils, depuis un
dossier vide, schéma JSON imposé si la requête en impose un), enregistre
la réponse (reponses/NN_role.json : date, modèle, coût, jetons, durée,
prompt, empreinte) et la rend au faux serveur. Les requêtes simultanées
(orchestrateur) partent en parallèle. Ce que claude -p ne transmet pas :
max_tokens (le modèle, claude-opus-5-6, est passé par --model).
« sans_schema » : la 1re requête d'extraction (REPONSES/01_extraire.json)
renvoyée N fois SANS schéma JSON, dans REPONSES/sans_schema/.

  python3 relais.py DOSSIER REPONSES     # jusqu'à DOSSIER/stop
  python3 relais.py sans_schema REPONSES N
"""
import datetime
import hashlib
import json
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path


def empreinte(p):
    tout = json.dumps(p, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def appeler(p, version):
    """Un appel à claude -p ; rend la sortie JSON brute."""
    with tempfile.TemporaryDirectory() as neutre:
        cmd = ["claude", "-p", p["message"],
               "--model", "claude-opus-5-6", "--output-format", "json",
               "--system-prompt", p["systeme"],
               "--tools", "", "--strict-mcp-config",
               "--setting-sources", "", "--no-session-persistence"]
        if p["schema"]:
            cmd += ["--json-schema", json.dumps(p["schema"],
                                                ensure_ascii=False)]
        t0 = time.time()
        r = subprocess.run(cmd, cwd=neutre, capture_output=True,
                           text=True, stdin=subprocess.DEVNULL,
                           check=True)
        return json.loads(r.stdout), time.time() - t0


def repondre(p, numero, role, version):
    """Appelle claude -p et range la réponse (dictionnaire)."""
    try:
        brut, mur = appeler(p, version)
    except (subprocess.CalledProcessError, ValueError) as e:
        brut, mur = {"is_error": True, "subtype": repr(e),
                     "usage": {}}, 0.0
    cle = "structured_output" if p["schema"] else "result"
    if brut.get("is_error") or cle not in brut:
        texte = None
        erreur = brut.get("subtype")
    else:
        texte = brut[cle]
        if p["schema"]:
            texte = json.dumps(texte, ensure_ascii=False)
        erreur = None
    u = brut["usage"]
    sortie = {
        "date": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        "outil": f"claude -p (Claude Code {version}), sans outils",
        "modele": list(brut.get("modelUsage", {})),
        "numero": numero, "role": role,
        "cout_usd": brut.get("total_cost_usd"),
        "duree_api_ms": brut.get("duration_api_ms"),
        "duree_claude_p_s": round(mur, 1),
        "jetons": {k: u.get(k, 0) for k in (
            "input_tokens", "cache_creation_input_tokens",
            "cache_read_input_tokens", "output_tokens")},
        "empreinte_prompt": empreinte(p),
        "prompt": p,
        "reponse": texte,
        "erreur": erreur,
    }
    return sortie


def ecrire(sortie, dossier):
    nom = f"{sortie['numero']:02d}_{sortie['role']}.json"
    (dossier / nom).write_text(
        json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
        "utf-8")
    return nom


def traiter(f, dossier, reponses, version):
    req = json.loads(f.read_text("utf-8"))
    p = {"systeme": req["systeme"], "message": req["texte"],
         "schema": req.get("schema")}
    sortie = repondre(p, req["numero"], req["role"], version)
    nom = ecrire(sortie, reponses)
    tmp = dossier / "fait" / (f.stem + ".tmp")
    tmp.write_text(json.dumps(sortie, ensure_ascii=False), "utf-8")
    tmp.rename(dossier / "fait" / f.name)   # écriture atomique
    print(nom, sortie["cout_usd"], "USD", flush=True)


def version_claude():
    return subprocess.run(["claude", "--version"], capture_output=True,
                          text=True).stdout.split()[0]


def sans_schema(reponses, n):
    """La 1re extraction de la chaîne, n fois, sans schéma imposé."""
    reponses = Path(reponses)
    r = json.loads((reponses / "01_extraire.json").read_text("utf-8"))
    p = dict(r["prompt"], schema=None)
    (reponses / "sans_schema").mkdir(exist_ok=True)
    version = version_claude()
    for i in range(1, n + 1):
        nom = ecrire(repondre(p, i, "extraire", version),
                     reponses / "sans_schema")
        print("sans_schema/" + nom, flush=True)


def main(dossier, reponses):
    dossier, reponses = Path(dossier), Path(reponses)
    for d in ("attente", "fait"):
        (dossier / d).mkdir(parents=True, exist_ok=True)
    reponses.mkdir(parents=True, exist_ok=True)
    version = version_claude()
    vus = set()
    while not (dossier / "stop").exists():
        for f in sorted((dossier / "attente").glob("*.json")):
            if f.name not in vus:
                vus.add(f.name)
                threading.Thread(target=traiter, args=(
                    f, dossier, reponses, version)).start()
        time.sleep(0.1)


if __name__ == "__main__":
    if sys.argv[1] == "sans_schema":
        sans_schema(sys.argv[2], int(sys.argv[3]))
    else:
        main(*sys.argv[1:3])
