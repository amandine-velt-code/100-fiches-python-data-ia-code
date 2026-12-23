"""Plomberie HTTP de servir.py (non imprimé dans la fiche).

lancer(predire, port) : chaque requête POST passe son corps (octets) à
predire(), qui renvoie (code HTTP, objet JSON) ; la réponse est envoyée
en JSON. Bibliothèque standard seulement (http.server, « pas pour la
production » d'après la documentation de Python).
"""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def lancer(predire, port):
    class Service(BaseHTTPRequestHandler):
        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            code, corps = predire(self.rfile.read(n))
            b = json.dumps(corps, ensure_ascii=False).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)

    ThreadingHTTPServer(("127.0.0.1", port), Service).serve_forever()
