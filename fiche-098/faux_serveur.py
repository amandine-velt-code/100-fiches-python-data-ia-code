"""Faux serveur local qui imite l'API Messages, pour tester assistant.py
sans réseau ni clé. Les réponses du « modèle » sont écrites ici à la main,
à l'avance : elles illustrent la mécanique (balises, sortie structurée,
contrôles dans le code), pas la qualité d'un vrai modèle. Règle : si
l'extrait nécessaire figure parmi ceux reçus, le « modèle » répond, sinon
il refuse. Deux erreurs sont voulues : q4 répond sans citer sa source ;
q6 cite une page sans rapport et conclut d'un silence (« rien ne
l'indique ») au lieu de refuser.
Le serveur note sur la sortie d'erreur ce qu'il reçoit.
Avec REJOUER=reponses, il renvoie à la place les VRAIES réponses de
Claude Opus 5.5 enregistrées par appeler_claude.sh (q1 à q10)."""
import json
import os
import re
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

SCENARIO = {  # question -> (extrait nécessaire, réponse, sources citées)
    "Combien de jours de télétravail par semaine ?":
        ("teletravail-2026", "Trois jours par semaine au plus.",
         ["teletravail-2026"]),
    "Jusqu'à combien un repas est-il remboursé ?":
        ("frais", "20 euros, sur justificatif.", ["frais"]),
    "Comment me connecter depuis chez moi ?":
        ("vpn", "Par le client VPN, avec identifiant et code.", ["vpn"]),
    "Comment libérer mon impression ?":
        ("imprimantes", "Poser son badge sur le lecteur.", []),
    "Combien de salariés sur le site de Lyon ?":
        ("sites", "40 salariés.", ["sites"]),
    "Le site de Lyon va-t-il fermer ?":
        ("sites", "Non, rien ne l'indique.", ["sites"]),
    "Quelle augmentation générale en 2026 ?":
        ("nao-2026", "2,1 % au 1er avril 2026.", ["nao-2026"]),
    "Combien de demandes de télétravail refusées ?":
        ("bilan-teletravail", "12 par semaine, dont 5 à Lyon.",
         ["bilan-teletravail"]),
}

VRAIES = {}  # message envoyé -> vraie réponse
if os.environ.get("REJOUER"):
    for f in Path(os.environ["REJOUER"]).glob("q*_1.json"):
        r = json.loads(f.read_text("utf-8"))
        VRAIES[r["prompt"]["message"]] = r["reponse"]


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if os.environ.get("REQUETES"):  # pour reel.py
            with open(os.environ["REQUETES"], "a", encoding="utf-8") as r:
                print(json.dumps(corps, ensure_ascii=False), file=r)
        texte = corps["messages"][0]["content"]
        question = re.search(r"<question>(.*)</question>", texte).group(1)
        ids = re.findall(r'<extrait id="([\w-]+)"', texte)
        print(json.dumps({"model": corps["model"],
                          "system": corps.get("system"),
                          "format": corps.get("output_config", {}).get("format"),
                          "question": question, "extraits": ids,
                          "contenu": texte}, ensure_ascii=False),
              file=sys.stderr, flush=True)
        requis, rep, src = SCENARIO.get(question, (None, "", []))
        sortie = ({"reponse": rep, "sources": src, "refus": False}
                  if requis in ids else
                  {"reponse": "Je ne sais pas.", "sources": [], "refus": True})
        if os.environ.get("REJOUER"):  # vraies réponses enregistrées
            sortie = VRAIES[texte.rstrip("\n")]
        r = {"id": "msg_local", "type": "message", "role": "assistant",
             "model": corps["model"], "stop_reason": "end_turn",
             "stop_sequence": None,
             "content": [{"type": "text",
                          "text": json.dumps(sortie, ensure_ascii=False)}],
             "usage": {"input_tokens": 300, "output_tokens": 30}}
        b = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
