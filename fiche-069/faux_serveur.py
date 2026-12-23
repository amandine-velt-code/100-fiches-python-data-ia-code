"""Faux serveur local qui imite l'API Messages, pour tester appel.py sans
réseau ni clé : la 1re requête reçoit une erreur 429 (trop de requêtes),
la suivante une réponse normale avec ses compteurs de tokens. Les nombres
renvoyés sont fixés ici : ce ne sont pas des mesures d'un vrai modèle."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

VU = []


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if os.environ.get("REQUETES"):  # pour reel.py
            with open(os.environ["REQUETES"], "a", encoding="utf-8") as r:
                print(json.dumps(corps, ensure_ascii=False), file=r)
        VU.append({"version": self.headers.get("anthropic-version"),
                   "retry": self.headers.get("x-stainless-retry-count"),
                   "cles": sorted(corps)})
        if len(VU) == 1:
            r = {"type": "error", "error": {"type": "rate_limit_error",
                                            "message": "trop de requêtes"}}
            self.send_response(429)
            self.send_header("retry-after", "1")
        else:
            r = {"id": "msg_local", "type": "message", "role": "assistant",
                 "model": corps["model"], "stop_reason": "end_turn",
                 "stop_sequence": None,
                 "content": [{"type": "thinking", "thinking": "",
                              "signature": "faux"},
                             {"type": "text",
                              "text": "Plasmopara viticola, un oomycète."}],
                 "usage": {"input_tokens": 40, "output_tokens": 12,
                           "cache_creation_input_tokens": 0,
                           "cache_read_input_tokens": 2600}}
            self.send_response(200)
            self.send_header("request-id", "req_local")
        b = json.dumps(r).encode()
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)
        if len(VU) == 2:
            print(json.dumps(VU), file=sys.stderr, flush=True)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
