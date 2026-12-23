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
model (Claude Opus 5.5 au lieu de 5.6) et max_tokens.

  python3 relais.py DOSSIER REPONSES     # jusqu'à DOSSIER/stop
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
               "--model", "claude-opus-5-5", "--output-format", "json",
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


def traiter(f, dossier, reponses, version):
    req = json.loads(f.read_text("utf-8"))
    p = {"systeme": req["systeme"], "message": req["texte"],
         "schema": req.get("schema")}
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
        "session_id": brut.get("session_id"),
        "numero": req["numero"], "role": req["role"],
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
    nom = f"{req['numero']:02d}_{req['role']}.json"
    (reponses / nom).write_text(
        json.dumps(sortie, ensure_ascii=False, indent=1) + "\n",
        "utf-8")
    tmp = dossier / "fait" / (f.stem + ".tmp")
    tmp.write_text(json.dumps(sortie, ensure_ascii=False), "utf-8")
    tmp.rename(dossier / "fait" / f.name)   # écriture atomique
    print(nom, sortie["cout_usd"], "USD", flush=True)


def main(dossier, reponses):
    dossier, reponses = Path(dossier), Path(reponses)
    for d in ("attente", "fait"):
        (dossier / d).mkdir(parents=True, exist_ok=True)
    reponses.mkdir(parents=True, exist_ok=True)
    version = subprocess.run(["claude", "--version"], capture_output=True,
                             text=True).stdout.split()[0]
    vus = set()
    while not (dossier / "stop").exists():
        for f in sorted((dossier / "attente").glob("*.json")):
            if f.name not in vus:
                vus.add(f.name)
                threading.Thread(target=traiter, args=(
                    f, dossier, reponses, version)).start()
        time.sleep(0.1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
