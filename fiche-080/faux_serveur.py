"""Faux serveur local qui imite l'API Messages d'Anthropic, pour
comparer deux agents (SDK seul, Pydantic AI) sans réseau ni clé.
Il accepte les requêtes avec fil de messages (« message threads »,
bêta : la 1re crée le fil, les suivantes n'envoient que le nouveau
message) et sans fil (tout l'historique à chaque requête).
Réponses du « modèle », écrites à la main (scénario de la fiche 76) :
1. decrire() ; 2. taux_echec("plantes"), mal écrit ; 3. après
l'erreur, taux_echec("Plantes") et taux_echec("toutes") ;
4. la conclusion : du texte, ou un appel à l'outil de sortie que le
framework a ajouté (outil inconnu du scénario), ou du JSON si la
requête impose un format de sortie.
Chaque requête reçue est écrite telle quelle (une ligne JSON :
en-têtes utiles, taille en octets, corps) dans le fichier argv[2].
REJOUER=reponses/essai_1.json : rejoue à la place la VRAIE trajectoire
de Claude Opus 5.5 (claude -p, appeler_claude.sh) : ses appels
d'outils, tour par tour, puis son vrai Verdict (sortie structurée)."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

CONNUS = {"decrire", "taux_echec"}
TEXTE = ("Oui : 8,9 % d'échecs pour Plantes (417 échantillons), "
         "plus du double des 4,0 % de l'ensemble.")
VERDICT = {"equipe": "Plantes", "taux": 8.9, "trop_eleve": True}


def outil(id_, nom, entree):
    return {"type": "tool_use", "id": id_, "name": nom, "input": entree}


SCENARIO = [
    [outil("toolu_1", "decrire", {})],
    [outil("toolu_2", "taux_echec", {"equipe": "plantes"})],
    [outil("toolu_3", "taux_echec", {"equipe": "Plantes"}),
     outil("toolu_4", "taux_echec", {"equipe": "toutes"})],
]
FILS = {}  # id de la dernière réponse -> historique complet
if os.environ.get("REJOUER"):  # la vraie trajectoire
    _t = json.load(open(os.environ["REJOUER"], encoding="utf-8"))
    SCENARIO = [[outil(b["id"], b["name"], b["input"]) for b in r]
                for r in _t["requetes"][:-1]]
    VERDICT = _t["sortie_structuree"]


def conclusion(corps):
    """Dernier tour : texte, outil de sortie ou JSON imposé."""
    autres = [t["name"] for t in corps.get("tools", [])
              if t.get("name") not in CONNUS]
    if autres:
        return [outil("toolu_5", autres[0], VERDICT)], "tool_use"
    fmt = (corps.get("output_config") or {}).get("format")
    if fmt:
        return [{"type": "text", "text": json.dumps(VERDICT)}], "end_turn"
    return [{"type": "text", "text": TEXTE}], "end_turn"


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        brut = self.rfile.read(int(self.headers["content-length"]))
        corps = json.loads(brut)
        with open(sys.argv[2], "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "chemin": self.path, "octets": len(brut),
                "beta": self.headers.get("anthropic-beta", ""),
                "agent": self.headers.get("user-agent", ""),
                "corps": corps}, ensure_ascii=False) + "\n")
        fil = corps.get("thread")
        if fil is None or fil["type"] == "create":
            histo = list(corps["messages"])
            outils = corps.get("tools", [])
        else:  # continue : ni system ni tools, seulement le nouveau
            assert "tools" not in corps and "system" not in corps
            histo, outils = FILS.pop(fil["previous_message_id"])
            histo = histo + corps["messages"]
        tour = (len(histo) - 1) // 2
        if tour < len(SCENARIO):
            contenu, arret = SCENARIO[tour], "tool_use"
        else:
            contenu, arret = conclusion({**corps, "tools": outils})
        if tour:  # chaque tool_use reçoit son tool_result
            res = {b["tool_use_id"] for b in histo[-1]["content"]
                   if b.get("type") == "tool_result"}
            assert res == {b["id"] for b in histo[-2]["content"]
                           if b["type"] == "tool_use"}
        id_ = f"msg_{tour}"
        FILS[id_] = (histo + [{"role": "assistant", "content": contenu}],
                     outils)
        r = {"id": id_, "type": "message", "role": "assistant",
             "model": corps["model"], "stop_reason": arret,
             "stop_sequence": None, "content": contenu,
             "usage": {"input_tokens": 600 + 150 * tour,
                       "output_tokens": 60}}
        b = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
