"""Faux serveur local qui imite l'API Messages, pour tester agent.py
sans réseau ni clé. Il gère les fils de messages (« message threads »,
beta) comme l'API : la 1re requête crée le fil (historique, system et
tools complets), les suivantes ne portent que les nouveaux messages.
Réponses du « modèle », écrites à la main : 1. decrire() ;
2. taux_echec("plantes"), mal écrit ; 3. après l'erreur,
taux_echec("Plantes") et taux_echec("toutes") ; 4. la conclusion.
Il note sur la sortie d'erreur ce qu'il reçoit et vérifie l'historique."""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


def outil(id_, nom, entree):
    return {"type": "tool_use", "id": id_, "name": nom, "input": entree}


SCENARIO = [
    [outil("toolu_1", "decrire", {})],
    [outil("toolu_2", "taux_echec", {"equipe": "plantes"})],
    [outil("toolu_3", "taux_echec", {"equipe": "Plantes"}),
     outil("toolu_4", "taux_echec", {"equipe": "toutes"})],
    [{"type": "text", "text": "Oui : 8,9 % d'échecs pour Plantes "
      "(417 échantillons), plus du double des 4,0 % de l'ensemble."}],
]
FILS = {}  # id de la dernière réponse -> historique complet


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        assert "message-threads-2026-08-12" in self.headers["anthropic-beta"]
        fil = corps["thread"]
        if fil["type"] == "create":
            assert "tools" in corps and "system" in corps
            histo = list(corps["messages"])
        else:  # continue : ni system ni tools, seulement le nouveau
            assert "tools" not in corps and "system" not in corps
            histo = FILS.pop(fil["previous_message_id"]) + corps["messages"]
        tour = (len(histo) - 1) // 2
        resultats = [b for b in histo[-1]["content"]
                     if isinstance(b, dict) and b.get("type") == "tool_result"] \
            if isinstance(histo[-1]["content"], list) else []
        print(json.dumps({"tour": tour, "fil": fil["type"],
                          "envoyes": len(corps["messages"]),
                          "historique": len(histo),
                          "resultats": resultats}, ensure_ascii=False),
              file=sys.stderr, flush=True)
        if tour:  # chaque tool_use reçoit son tool_result
            assert {r["tool_use_id"] for r in resultats} == {
                b["id"] for b in histo[-2]["content"] if b["type"] == "tool_use"}
        contenu = [{"type": "thinking", "thinking": "",
                    "signature": "signature-factice"}] + SCENARIO[tour]
        arret = "tool_use" if SCENARIO[tour][0]["type"] == "tool_use" \
            else "end_turn"
        id_ = f"msg_{tour}"
        FILS[id_] = histo + [{"role": "assistant", "content": contenu}]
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
