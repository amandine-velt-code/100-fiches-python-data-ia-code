"""Petit serveur local qui imite une API de mesures météo, pour
tester les scripts de la fiche sans réseau ni vraie clé.
- GET /mesures?station=X : attend DELAI s (comme un service distant),
  puis 200 + JSON ; 404 si la station est inconnue ; 401 si l'en-tête
  Authorization ne contient pas la clé de $METEO_CLE.
- GET /stats : nombre maximal de requêtes traitées en même temps
  depuis le dernier appel, puis remise à zéro.
Usage : python serveur.py PORT"""
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

DELAI = 0.25
TEMPERATURES = {"Brest": 9.1, "Colmar": 1.8, "Dijon": 2.6,
                "Lille": 5.0, "Lyon": 4.2, "Nice": 11.3, "Pau": 7.9,
                "Tours": 5.6, "Saint-Étienne": 3.1}
CLE = os.environ["METEO_CLE"]
verrou = threading.Lock()
en_cours = 0
maximum = 0


class Api(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # connexions gardées ouvertes
    disable_nagle_algorithm = True  # pas de retard de 40 ms

    def log_message(self, *a):
        pass

    def repondre(self, code, donnees):
        b = json.dumps(donnees, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        global en_cours, maximum
        url = urlsplit(self.path)
        if url.path == "/stats":
            with verrou:
                m, maximum = maximum, 0
            return self.repondre(200, {"max_simultanees": m})
        if self.headers.get("authorization") != f"Bearer {CLE}":
            return self.repondre(401, {"erreur": "clé invalide"})
        with verrou:
            en_cours += 1
            maximum = max(maximum, en_cours)
        time.sleep(DELAI)
        with verrou:
            en_cours -= 1
        station = parse_qs(url.query).get("station", [""])[0]
        if station not in TEMPERATURES:
            return self.repondre(404, {"erreur": "station inconnue"})
        self.repondre(200, {"station": station,
                            "temperature": TEMPERATURES[station]})


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Api).serve_forever()
