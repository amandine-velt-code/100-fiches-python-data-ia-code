"""La même tâche que agent_pai.py, posée au VRAI modèle (non imprimé).
Python standard pour ce qui tourne sur l'hôte (appeler_claude.sh) ;
« verifier » tourne dans l'image (FastMCP).

claude -p reçoit le prompt système et la question d'agent_pai.py, les
deux outils servis par serveur_mcp.py (MCP) et, par --json-schema, le
schéma de Verdict tel que Pydantic AI l'envoie (output_config, capté
par le faux serveur : reponses/requete_pai.json). Ce que claude -p ne
transmet pas : model (Claude Opus 5.5 au lieu de 5.6), max_tokens,
tool_choice ; il ajoute ses propres instructions.

  python3 reel.py systeme | question | schema
  python3 reel.py enregistrer META < brut.jsonl > essai.json
  python3 reel.py resumer essai.json
  python reel.py verifier essai.json        # dans l'image
"""
import ast
import datetime
import hashlib
import json
import sys
from pathlib import Path

ICI = Path(__file__).parent


def source():
    return ast.parse((ICI / "agent_pai.py").read_text("utf-8"))


def systeme():
    return next(ast.literal_eval(n.value) for n in source().body
                if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", "") == "SYSTEME")


def question():
    """1er argument de agent.run_sync(...)."""
    return next(ast.literal_eval(n.args[0])
                for n in ast.walk(source())
                if isinstance(n, ast.Call)
                and getattr(n.func, "attr", "") == "run_sync")


def schema():
    """Schéma de Verdict, tel que Pydantic AI l'a envoyé."""
    c = json.loads((ICI / "reponses/requete_pai.json")
                   .read_text("utf-8"))
    return c["output_config"]["format"]["schema"]


def empreinte(*parts):
    tout = json.dumps(parts, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def court(nom):
    return nom.split("__")[-1]


def texte(contenu):
    if isinstance(contenu, str):
        return contenu
    return "\n".join(b.get("text", "") for b in contenu)


def enregistrer(meta):
    lignes = [json.loads(l) for l in sys.stdin if l.strip()]
    init = next(l for l in lignes if l["type"] == "system"
                and l.get("subtype") == "init")
    fin = next(l for l in lignes if l["type"] == "result")
    req, ordre, resultats = {}, [], {}
    for l in lignes:
        if l["type"] == "assistant":
            m = l["message"]
            if m["id"] not in req:      # une requête à l'API
                ordre.append(m["id"])
                req[m["id"]] = []
            for b in m["content"]:
                if b["type"] == "tool_use":
                    req[m["id"]].append({
                        "type": "tool_use", "name": court(b["name"]),
                        "input": b["input"], "id": b["id"]})
                elif b["type"] == "text":
                    req[m["id"]].append({"type": "text",
                                         "text": b["text"]})
        elif l["type"] == "user" and isinstance(
                l["message"]["content"], list):
            for b in l["message"]["content"]:
                if b.get("type") == "tool_result":
                    resultats[b["tool_use_id"]] = {
                        "contenu": texte(b["content"]),
                        "erreur": bool(b.get("is_error"))}
    u = fin["usage"]
    sortie = {
        "date": datetime.datetime.now().astimezone().isoformat(
            timespec="seconds"),
        **{k: meta[k] for k in ("outil", "systeme", "message",
                                "schema", "autorises", "options")},
        "modele": list(fin["modelUsage"]),
        "session_id": fin["session_id"],
        "empreinte_prompt": empreinte(
            meta["systeme"], meta["message"], meta["schema"],
            meta["autorises"], meta["options"]),
        "outils_vus": init["tools"],
        "serveurs_mcp": [(s["name"], s["status"])
                         for s in init["mcp_servers"]],
        "requetes": [req[i] for i in ordre],
        "resultats": resultats,
        "refus": fin.get("permission_denials", []),
        "reponse": fin.get("result"),
        "sortie_structuree": fin.get("structured_output"),
        "fin": [fin["subtype"], fin.get("stop_reason")],
        "est_erreur": fin["is_error"],
        "duree_api_ms": fin.get("duration_api_ms"),
        "jetons": {
            "entree": u["input_tokens"]
            + u["cache_creation_input_tokens"]
            + u["cache_read_input_tokens"],
            "dont_cache_lu": u["cache_read_input_tokens"],
            "sortie": u["output_tokens"]},
        "cout_usd": fin["total_cost_usd"],
    }
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


def resumer(chemin):
    t = json.load(open(chemin, encoding="utf-8"))
    for i, r in enumerate(t["requetes"]):
        for b in r:
            if b["type"] == "tool_use":
                x = t["resultats"].get(b["id"], {})
                err = "[erreur] " if x.get("erreur") else ""
                print(f"tour {i} : {b['name']}({b['input']})"
                      f" -> {err}{x.get('contenu')}")
    print("sortie :", json.dumps(t["sortie_structuree"],
                                 ensure_ascii=False))
    j = t["jetons"]
    print(f"{len(t['requetes'])} requêtes ; {j['entree']} + "
          f"{j['sortie']} jetons ; {t['cout_usd']:.3f} USD")


def verifier(chemin):
    import asyncio
    from fastmcp import Client
    from serveur_mcp import mcp
    t = json.load(open(chemin, encoding="utf-8"))
    assert t["modele"] == ["claude-opus-5-5"]
    assert t["outil"].startswith("claude -p (Claude Code 2.1.333) + MCP")
    assert (t["systeme"], t["message"], t["schema"]) == (
        systeme(), question(), schema())
    assert t["empreinte_prompt"] == empreinte(
        t["systeme"], t["message"], t["schema"], t["autorises"],
        t["options"])
    o = t["options"]
    assert o[o.index("--tools") + 1] == ""
    assert o[o.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in o
    assert t["fin"][0] == "success" and not t["est_erreur"]
    assert set(t["sortie_structuree"]) == set(t["schema"]["properties"])

    async def rejouer():
        async with Client(mcp) as c:
            for r in t["requetes"]:
                for b in r:
                    if b["type"] != "tool_use" or \
                            b["name"] not in ("decrire", "taux_echec"):
                        continue
                    x = await c.call_tool(b["name"], b["input"],
                                          raise_on_error=False)
                    obtenu = "\n".join(y.text for y in x.content)
                    assert obtenu in t["resultats"][b["id"]]["contenu"]
    asyncio.run(rejouer())
    print(f"essai réel vérifié : {t['cout_usd']:.3f} USD")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("systeme", "question"):
        print(globals()[a[0]]())
    elif a[0] == "schema":
        print(json.dumps(schema(), ensure_ascii=False))
    elif a[0] == "enregistrer":
        enregistrer(json.load(open(a[1], encoding="utf-8")))
    elif a[0] == "resumer":
        resumer(a[1])
    elif a[0] == "verifier":
        verifier(a[1])
    else:
        sys.exit(__doc__)
