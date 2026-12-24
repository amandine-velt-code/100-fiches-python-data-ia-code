"""Range et résume les traces RÉELLES de l'agent (vrai modèle appelé par
claude -p, outils servis par serveur_mcp.py). Non imprimé dans la fiche ;
appelé par appeler_claude.sh (sur l'hôte) et tester_code.sh (dans
l'image, sans rappeler le modèle).

  python3 trace_reelle.py enregistrer META.json < brut.jsonl > trace.json
  python3 trace_reelle.py resumer trace.json
  python trace_reelle.py verifier SOURCE.py [nombre…] -- trace.json…
    (dans l'image, depuis un dossier qui contient serveur_mcp.py : les
    outils sont rejoués par le même serveur, sans modèle ; « nombre » :
    nombres de la réponse calculés par le modèle lui-même, admis)

brut.jsonl : sortie de claude -p --output-format stream-json --verbose.
On n'en garde que la conversation (appels, résultats, textes), les
refus, les tokens et le coût : ni le dossier de travail, ni les réglages
ou l'état du compte (quotas) que le flux contient aussi, ni session_id.
"""
import datetime
import hashlib
import json
import sys
import textwrap


def empreinte(meta):
    """Empreinte de ce qui est envoyé : prompt système, message,
    outils autorisés, options de claude -p."""
    tout = json.dumps([meta["systeme"], meta["message"],
                       meta["autorises"], meta["options"]],
                      ensure_ascii=False)
    return hashlib.sha256(tout.encode("utf-8")).hexdigest()


def texte(contenu):
    """Contenu d'un tool_result : chaîne ou liste de blocs texte."""
    if isinstance(contenu, str):
        return contenu
    return "\n".join(b.get("text", "") for b in contenu)


def date(lignes):
    """Heure du premier message daté du flux, à l'heure locale."""
    h = next(l["timestamp"] for l in lignes if "timestamp" in l)
    d = datetime.datetime.fromisoformat(h.replace("Z", "+00:00"))
    return d.astimezone().isoformat(timespec="seconds")


def enregistrer(meta):
    lignes = [json.loads(l) for l in sys.stdin if l.strip()]
    init = next(l for l in lignes if l["type"] == "system"
                and l.get("subtype") == "init")
    fin = next(l for l in lignes if l["type"] == "result")
    requetes, trace = [], []
    for l in lignes:
        if l["type"] == "assistant":
            m = l["message"]
            if m["id"] not in requetes:   # une requête à l'API
                requetes.append(m["id"])
            tour = requetes.index(m["id"])
            for b in m["content"]:
                if b["type"] == "tool_use":
                    trace.append({"tour": tour, "appel": b["name"],
                                  "arguments": b["input"],
                                  "id": b["id"]})
                elif b["type"] == "text":
                    trace.append({"tour": tour, "texte": b["text"]})
                elif b["type"] == "thinking":  # texte non transmis
                    trace.append({"tour": tour, "reflexion":
                                  len(b.get("thinking", ""))})
        elif l["type"] == "user" and isinstance(
                l["message"]["content"], list):
            for b in l["message"]["content"]:
                if b.get("type") == "tool_result":
                    trace.append({"resultat": b["tool_use_id"],
                                  "contenu": texte(b["content"]),
                                  "erreur": bool(b.get("is_error"))})
        elif l["type"] == "system" and \
                l.get("subtype") == "permission_denied":
            trace.append({"refus": {k: v for k, v in l.items()
                                    if k not in ("session_id", "uuid")}})
    u = fin["usage"]
    sortie = {
        "date": date(lignes),
        "outil": meta["outil"],
        "modele": list(fin["modelUsage"]),
        "options": meta["options"],
        "systeme": meta["systeme"],
        "message": meta["message"],
        "autorises": meta["autorises"],
        "empreinte_prompt": empreinte(meta),
        "outils_vus": init["tools"],
        "mode_permissions": init["permissionMode"],
        "serveurs_mcp": [(s["name"], s["status"])
                         for s in init["mcp_servers"]],
        "trace": trace,
        "refus": fin.get("permission_denials", []),
        "reponse": fin.get("result"),
        "fin": [fin["subtype"], fin.get("stop_reason"),
                fin.get("terminal_reason")],
        "est_erreur": fin["is_error"],
        "requetes_api": len(requetes),
        "num_turns": fin.get("num_turns"),
        "duree_ms": fin.get("duration_ms"),
        "jetons": {
            "entree": u["input_tokens"]
            + u["cache_creation_input_tokens"]
            + u["cache_read_input_tokens"],
            "dont_cache_lu": u["cache_read_input_tokens"],
            "dont_cache_ecrit": u["cache_creation_input_tokens"],
            "sortie": u["output_tokens"],
            "dont_reflexion": u.get("output_tokens_details", {})
            .get("thinking_tokens")},
        "cout_usd": fin["total_cost_usd"],
        "base_cout": [m.get("costBasis") for m in
                      fin["modelUsage"].values()],
    }
    sortie.update(meta.get("en_plus", {}))
    json.dump(sortie, sys.stdout, ensure_ascii=False, indent=1)
    print()


def court(nom):
    """mcp__labo__taux_echec -> taux_echec"""
    return nom.split("__")[-1]


def ecrire(ligne, retrait=""):
    """Imprime une ligne coupée à 52 caractères (largeur du livre)."""
    print(textwrap.fill(ligne, 52, subsequent_indent=retrait)
          if ligne else "")


def resumer(chemin):
    """Même forme que la sortie du faux serveur : tour, appel, résultat."""
    t = json.load(open(chemin, encoding="utf-8"))
    res = {x["resultat"]: x for x in t["trace"] if "resultat" in x}
    for x in t["trace"]:
        if "appel" in x:
            ecrire(f"tour {x['tour']} : {court(x['appel'])}"
                   f"({x['arguments']})", "   ")
            r = res.get(x["id"])
            if r is not None:
                err = "[erreur] " if r["erreur"] else ""
                ecrire(f"   -> {err}{r['contenu']}", "      ")
    for ligne in t["reponse"].splitlines():
        ecrire(ligne)
    j = t["jetons"]
    cout = f"{t['cout_usd']:.3f}".replace(".", ",")
    ecrire(f"tokens : {j['entree']} en entrée (dont "
           f"{j['dont_cache_lu']} relus du cache), {j['sortie']} en "
           f"sortie ; {t['requetes_api']} requêtes ; coût estimé "
           f"{cout} USD")


def prompts(source):
    """Prompt système et message tels que le code imprimé les envoie."""
    import ast
    from pathlib import Path
    v = {n.targets[0].id: n.value
         for n in ast.parse(Path(source).read_text("utf-8")).body
         if isinstance(n, ast.Assign) and getattr(
             n.targets[0], "id", "") in ("SYSTEME", "question", "debut")}
    systeme = ast.literal_eval(v["SYSTEME"]) if "SYSTEME" in v else ""
    if "question" in v:
        return systeme, ast.literal_eval(v["question"])
    notes = Path("memoire.md").read_text("utf-8")  # mémoire de départ
    expr = ast.Expression(v["debut"])
    return systeme, eval(compile(expr, source, "eval"), {"notes": notes})


def nombres(texte_):
    """Nombres d'un texte, virgule décimale, espaces de milliers ôtés."""
    import re
    t = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", texte_)
    return [x.replace(",", ".") for x in
            re.findall(r"(?<![\w.])\d+(?:[.,]\d+)?", t)]


def verifier(source, admis, chemins):
    import asyncio
    from pathlib import Path
    from fastmcp import Client
    from serveur_mcp import mcp
    systeme, message = prompts(source)
    total = 0.0

    async def rejouer(t):
        async with Client(mcp) as c:
            noms = sorted(o.name for o in await c.list_tools())
            serveur = t["serveurs_mcp"][0][0]
            assert t["serveurs_mcp"] == [[serveur, "connected"]]
            assert sorted(t["outils_vus"]) == [
                f"mcp__{serveur}__{n}" for n in noms], t["outils_vus"]
            refuses = {r["tool_use_id"] for r in t["refus"]}
            res = {x["resultat"]: x for x in t["trace"]
                   if "resultat" in x}
            for x in t["trace"]:
                if "appel" not in x:
                    continue
                assert x["appel"] in t["outils_vus"], x
                assert (x["appel"] in t["autorises"]) != (
                    x["id"] in refuses), x  # autorisé ou refusé
                if x["id"] in refuses:
                    continue
                r = await c.call_tool(court(x["appel"]),
                                      x["arguments"],
                                      raise_on_error=False)
                obtenu = "\n".join(b.text for b in r.content)
                assert (obtenu, r.is_error) == (
                    res[x["id"]]["contenu"],
                    res[x["id"]]["erreur"]), (x, obtenu)
            return [res[i]["contenu"] for i in res]

    for chemin in chemins:
        t = json.load(open(chemin, encoding="utf-8"))
        assert t["modele"] == ["claude-opus-5-6"], chemin
        assert "session_id" not in t, chemin
        assert t["outil"].startswith(
            "claude -p (Claude Code 2.1.333) + MCP"), chemin
        assert t["empreinte_prompt"] == empreinte(t), chemin
        assert (t["systeme"], t["message"]) == (systeme, message), chemin
        for o in ("--tools", "--strict-mcp-config", "--setting-sources",
                  "--permission-mode"):
            assert o in t["options"], (chemin, o)
        i = t["options"].index
        assert t["options"][i("--tools") + 1] == "", chemin
        assert t["options"][i("--setting-sources") + 1] == "", chemin
        assert t["options"][i("--permission-mode") + 1] == "dontAsk"
        assert t["fin"][:2] == ["success", "end_turn"], chemin
        assert not t["est_erreur"], chemin
        resultats = asyncio.run(rejouer(t))
        # fiche 77 : fichiers laissés dans le bac à sable (à rejouer
        # dans une copie neuve, une trace à la fois)
        for f, contenu in t.get("bac_a_sable", {}).items():
            p = Path(f)
            assert (p.read_text("utf-8") if p.exists() else None) \
                == contenu, (chemin, f)
        vus = set(nombres(" ".join(resultats)))
        manquants = [n for n in nombres(t["reponse"])
                     if n not in vus and n not in admis]
        assert not manquants, (chemin, manquants)
        total += t["cout_usd"]
    return total


if __name__ == "__main__":
    if sys.argv[1] == "enregistrer":
        enregistrer(json.load(open(sys.argv[2], encoding="utf-8")))
    elif sys.argv[1] == "resumer":
        resumer(sys.argv[2])
    elif sys.argv[1] == "verifier":
        k = sys.argv.index("--")
        admis = {n.replace(",", ".") for n in sys.argv[3:k]}
        cout = verifier(sys.argv[2], admis, sys.argv[k + 1:])
        print(f"traces réelles vérifiées : {len(sys.argv) - k - 1}, "
              f"{cout:.3f} USD (estimation de Claude Code)")
    else:
        sys.exit(__doc__)
