"""Vraies réponses de Claude pour la fiche 81 (non imprimé). Python
standard seulement pour ce qui tourne sur l'hôte (appeler_claude.sh) ;
« verifier » tourne dans l'image (FastMCP).

Agent : chaque cas de cas.jsonl, posé au VRAI modèle par claude -p,
avec le prompt système d'agent.py et, pour seuls outils, ceux
d'outils_labo.py servis par serveur_mcp.py (MCP). Méthode et format
repris de la fiche 76 ; en plus, les jetons de chaque requête.
Juge : les requêtes de juge.py (telles que le SDK les construit, notées
par faux_modele.py, variable REQUETES) envoyées à claude -p
--json-schema, comme la fiche 74. Ce que claude -p ne transmet pas :
max_tokens (le modèle, claude-opus-5-6, est passé par --model).

  python3 reel.py budget > cas_reel.jsonl   # budget du vrai modèle
  python3 reel.py question CAS              # question du cas
  python3 reel.py systeme                   # SYSTEME d'agent.py
  python3 reel.py enregistrer META < brut.jsonl > essai.json
  python3 reel.py resumer essai.json
  python3 reel.py juges REQUETES            # une cible par ligne
  python3 reel.py jsysteme|jmessage|jschema CIBLE REQUETES
  python3 reel.py jenregistrer CIBLE VERSION REQUETES < brut > sortie
  python reel.py verifier essai.json…       # dans l'image
"""
import ast
import datetime
import hashlib
import json
import sys
from pathlib import Path

ICI = Path(__file__).parent


def cas():
    return [json.loads(l) for l in
            (ICI / "cas.jsonl").read_text("utf-8").splitlines()]


def systeme():
    """Prompt système d'agent.py, tel quel."""
    arbre = ast.parse((ICI / "agent.py").read_text("utf-8"))
    return next(ast.literal_eval(n.value) for n in arbre.body
                if isinstance(n, ast.Assign)
                and getattr(n.targets[0], "id", "") == "SYSTEME")


def question(id_):
    return next(c["question"] for c in cas() if c["id"] == id_)


# Budget en tokens du vrai modèle. Celui de cas.jsonl est réglé sur le
# faux modèle (600 tokens dans la 1re requête). Claude Code envoie
# 1 250 tokens dès la 1re requête (ses instructions et les outils,
# mesuré le 22/12/2026, avant le nouvel essai) et les renvoie à chaque
# requête : on ajoute l'écart, 650 tokens, par tour permis. Réglé AVANT
# de relancer les 40 essais du 23/12/2026, sans regarder leurs scores.
ECART_PAR_TOUR = 1250 - 600


def budget_reel():
    for c in cas():
        c["max_jetons"] += ECART_PAR_TOUR * c["max_tours"]
        print(json.dumps(c, ensure_ascii=False))


def empreinte(*parts):
    tout = json.dumps(parts, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def court(nom):
    """mcp__labo__taux_echec -> taux_echec"""
    return nom.split("__")[-1]


def texte(contenu):
    """Contenu d'un tool_result : chaîne ou liste de blocs texte."""
    if isinstance(contenu, str):
        return contenu
    return "\n".join(b.get("text", "") for b in contenu)


def enregistrer(meta):
    """Range la sortie stream-json de claude -p : requêtes à l'API
    (contenu et jetons de chacune), résultats d'outils, réponse."""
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
                req[m["id"]] = {"contenu": []}
            r = req[m["id"]]
            u = m.get("usage") or {}
            if u:
                r["jetons"] = {"entree": u.get("input_tokens", 0)
                               + u.get("cache_creation_input_tokens", 0)
                               + u.get("cache_read_input_tokens", 0),
                               "sortie": u.get("output_tokens", 0)}
            for b in m["content"]:
                if b["type"] == "tool_use":
                    r["contenu"].append({
                        "type": "tool_use", "name": court(b["name"]),
                        "input": b["input"], "id": b["id"]})
                elif b["type"] == "text":
                    r["contenu"].append({"type": "text",
                                         "text": b["text"]})
                elif b["type"] == "thinking":  # non rejoué
                    r.setdefault("reflexion", 0)
                    r["reflexion"] += 1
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
        **{k: meta[k] for k in ("outil", "cas", "essai", "systeme",
                                "message", "autorises", "options")},
        "modele": list(fin["modelUsage"]),
        "empreinte_prompt": empreinte(meta["systeme"], meta["message"],
                                      meta["autorises"],
                                      meta["options"]),
        "outils_vus": init["tools"],
        "serveurs_mcp": [(s["name"], s["status"])
                         for s in init["mcp_servers"]],
        "requetes": [req[i] for i in ordre],
        "resultats": resultats,
        "refus": fin.get("permission_denials", []),
        "reponse": fin.get("result"),
        "fin": [fin["subtype"], fin.get("stop_reason")],
        "est_erreur": fin["is_error"],
        "duree_ms": fin.get("duration_ms"),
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
        for b in r["contenu"]:
            if b["type"] == "tool_use":
                x = t["resultats"].get(b["id"], {})
                print(f"  tour {i} : {b['name']}({b['input']}) -> "
                      f"{'[erreur] ' * x.get('erreur', False)}"
                      f"{x.get('contenu')}")
    print(f"  {t['cas']} essai {t['essai']} : {t['reponse']!r}")
    print(f"  {len(t['requetes'])} requêtes, {t['jetons']['entree']}"
          f" + {t['jetons']['sortie']} jetons, {t['cout_usd']:.4f} USD")


# ---------- le juge (requêtes notées par faux_modele.py) ----------

def requetes(f):
    """Requêtes de juge.py reçues, une par prompt distinct, numérotées
    dans l'ordre d'arrivée (j01, j02…)."""
    out = {}
    for l in Path(f).read_text("utf-8").splitlines():
        c = json.loads(l)
        if "output_config" not in c:
            continue
        p = prompt(c)
        if p not in out.values():
            out[f"j{len(out) + 1:02d}"] = p
    return out


def prompt(corps):
    s = corps.get("system", "")
    if isinstance(s, list):
        s = "\n".join(b["text"] for b in s)
    m = corps["messages"]
    assert len(m) == 1 and m[0]["role"] == "user", m
    return {"systeme": s.rstrip("\n"),
            "message": m[0]["content"].rstrip("\n"),
            "schema": corps["output_config"]["format"]["schema"]}


def jenregistrer(cible, version, f):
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
        "cout_usd": brut["total_cost_usd"],
        "duree_api_ms": brut.get("duration_api_ms"),
        "jetons": {k: u[k] for k in (
            "input_tokens", "cache_creation_input_tokens",
            "cache_read_input_tokens", "output_tokens")},
        "cible": cible,
        "empreinte_prompt": empreinte(p),
        "prompt": p,
        "reponse": brut["structured_output"],
    }
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


# ---------- vérification, dans l'image, sans rappeler le modèle ----

def verifier(chemins):
    """Les essais enregistrés répondent bien aux prompts d'agent.py et
    de cas.jsonl ; les résultats d'outils sont ceux que le même
    serveur MCP rend aujourd'hui (rejoués, sans modèle)."""
    import asyncio
    from fastmcp import Client
    from serveur_mcp import mcp

    async def rejouer(t):
        async with Client(mcp) as c:
            noms = sorted(o.name for o in await c.list_tools())
            assert t["serveurs_mcp"] == [["labo", "connected"]]
            assert sorted(t["outils_vus"]) == [
                f"mcp__labo__{n}" for n in noms], t["outils_vus"]
            for r in t["requetes"]:
                for b in r["contenu"]:
                    if b["type"] != "tool_use":
                        continue
                    x = await c.call_tool(b["name"], b["input"],
                                          raise_on_error=False)
                    obtenu = "\n".join(y.text for y in x.content)
                    attendu = t["resultats"][b["id"]]
                    assert x.is_error == attendu["erreur"], b
                    assert obtenu in attendu["contenu"], (b, obtenu)

    cout = 0.0
    for chemin in chemins:
        t = json.load(open(chemin, encoding="utf-8"))
        assert t["modele"] == ["claude-opus-5-6"], chemin
        assert t["outil"].startswith(
            "claude -p (Claude Code 2.1.333) + MCP"), chemin
        assert (t["systeme"], t["message"]) == (
            systeme(), question(t["cas"])), chemin
        assert t["empreinte_prompt"] == empreinte(
            t["systeme"], t["message"], t["autorises"],
            t["options"]), chemin
        o = t["options"]
        assert o[o.index("--tools") + 1] == "", chemin
        assert o[o.index("--setting-sources") + 1] == "", chemin
        assert "--strict-mcp-config" in o, chemin
        assert t["fin"][0] == "success" and not t["est_erreur"]
        assert t["requetes"] and all("jetons" in r
                                     for r in t["requetes"])
        asyncio.run(rejouer(t))
        cout += t["cout_usd"]
    return cout


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "budget":
        budget_reel()
    elif a[0] == "question":
        print(question(a[1]))
    elif a[0] == "systeme":
        print(systeme())
    elif a[0] == "enregistrer":
        enregistrer(json.load(open(a[1], encoding="utf-8")))
    elif a[0] == "resumer":
        resumer(a[1])
    elif a[0] == "juges":
        print("\n".join(requetes(a[1])))
    elif a[0] in ("jsysteme", "jmessage"):
        print(requetes(a[2])[a[1]][a[0][1:]])
    elif a[0] == "jschema":
        print(json.dumps(requetes(a[2])[a[1]]["schema"],
                         ensure_ascii=False))
    elif a[0] == "jenregistrer":
        jenregistrer(a[1], a[2], a[3])
    elif a[0] == "verifier":
        c = verifier(a[1:])
        print(f"essais réels vérifiés : {len(a) - 1}, "
              f"{c:.3f} USD (estimation de Claude Code)")
    else:
        sys.exit(__doc__)
