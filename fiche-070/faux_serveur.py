"""Faux serveur local qui imite l'API Messages, pour tester api.py sans
réseau ni clé. Il renvoie toujours le même texte JSON (écrit ici, pas
produit par un modèle) et note sur la sortie d'erreur le corps reçu."""
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

TEXTE = ('{"parcelle": "P12", "culture": "blé", "jour": "2026-07-08",'
         ' "rendement": 7.4, "maladies": ["septoriose"]}')
if len(sys.argv) > 2:   # mode « hors bornes » : 74 t/ha
    TEXTE = TEXTE.replace("7.4", "74")


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if os.environ.get("REQUETES"):  # pour reel.py
            with open(os.environ["REQUETES"], "a", encoding="utf-8") as r:
                print(json.dumps(corps, ensure_ascii=False), file=r)
        print(json.dumps(corps, ensure_ascii=False), file=sys.stderr,
              flush=True)
        r = {"id": "msg_local", "type": "message", "role": "assistant",
             "model": corps["model"], "stop_reason": "end_turn",
             "stop_sequence": None,
             "content": [{"type": "text", "text": TEXTE}],
             "usage": {"input_tokens": 180, "output_tokens": 30}}
        b = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
