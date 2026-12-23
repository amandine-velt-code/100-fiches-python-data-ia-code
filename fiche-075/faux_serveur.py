"""Faux serveur local qui imite l'API Messages, pour tester agent.py sans
réseau ni clé. Les réponses du « modèle » sont écrites ici à la main :
1er appel, il demande rendement("p12") ; s'il reçoit une erreur, il
redemande "P12" et la moyenne ; puis il conclut. Il note sur la sortie
d'erreur ce qu'il reçoit. Chaque réponse commence par un bloc de réflexion
(thinking) vide, comme sur Opus 5.6, qui doit lui revenir tel quel."""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


def outil(id_, nom, entree):
    return {"type": "tool_use", "id": id_, "name": nom, "input": entree}


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        msgs = corps["messages"]
        dernier = msgs[-1]["content"]
        resultats = [b for b in dernier if isinstance(b, dict)
                     and b.get("type") == "tool_result"] \
            if isinstance(dernier, list) else []
        print(json.dumps({"n_messages": len(msgs),
                          "outils": [o["name"] for o in corps["tools"]],
                          "strict": [o.get("strict") for o in corps["tools"]],
                          "resultats": resultats}, ensure_ascii=False),
              file=sys.stderr, flush=True)
        if len(msgs) > 1:  # l'assistant renvoyé tel quel, réflexion comprise
            renvoye = msgs[-2]["content"]
            assert renvoye[0]["type"] == "thinking", renvoye
            ids = {r["tool_use_id"] for r in resultats}
            assert ids == {b["id"] for b in renvoye
                           if b["type"] == "tool_use"}, renvoye
        if not resultats:
            contenu, arret = [outil("toolu_1", "rendement",
                                    {"parcelle": "p12"})], "tool_use"
        elif resultats[0]["tool_use_id"] == "toolu_1":
            assert resultats[0]["is_error"] is True
            contenu, arret = [outil("toolu_2", "rendement",
                                    {"parcelle": "P12"}),
                              outil("toolu_3", "moyenne", {})], "tool_use"
        else:
            ids = sorted(r["tool_use_id"] for r in resultats)
            assert ids == ["toolu_2", "toolu_3"], ids
            contenu = [{"type": "text", "text":
                        "Oui : 7,4 t/ha pour P12, contre 7,17 t/ha "
                        "en moyenne."}]
            arret = "end_turn"
        reflexion = {"type": "thinking", "thinking": "",
                     "signature": "signature-factice"}
        contenu = [reflexion] + contenu
        r = {"id": "msg_local", "type": "message", "role": "assistant",
             "model": corps["model"], "stop_reason": arret,
             "stop_sequence": None, "content": contenu,
             "usage": {"input_tokens": 300, "output_tokens": 40}}
        b = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
