"""Faux serveur local qui imite l'API Messages, pour tester generation.py
sans réseau ni clé. Les verdicts du « juge » sont écrits ici à la main,
à l'avance : ils illustrent la mécanique (prompt, sortie structurée,
agrégation), pas la qualité d'un vrai modèle. Deux verdicts diffèrent
volontairement de l'annotation humaine (q7 plus strict que l'humain,
q8 trop indulgent). Le serveur note sur la sortie d'erreur ce qu'il reçoit.
Avec REJOUER=reponses, il renvoie à la place les VRAIS verdicts de
Claude Opus 5.6 enregistrés par appeler_claude.sh (un par question)."""
import json
import os
import re
import sys
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

NON = {  # question -> affirmations jugées hors extraits
    "Quelle dose d'azote pour le blé ?": ["100 à 150 kg par hectare"],
    "Pourquoi ne pas rouler sur une terre mouillée ?":
        ["un sol humide se tasse"],
    "Quand semer le tournesol ?": ["le tournesol se sème en avril"],
}

VRAIS = {}
if os.environ.get("REJOUER"):
    for f in sorted(Path(os.environ["REJOUER"]).glob("q*_1.json")):
        r = json.loads(f.read_text("utf-8"))
        q = re.match(r"Question : (.*)", r["prompt"]["message"])
        VRAIS[q.group(1)] = r["reponse"]


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        if os.environ.get("REQUETES"):  # pour reel.py
            with open(os.environ["REQUETES"], "a", encoding="utf-8") as r:
                print(json.dumps(corps, ensure_ascii=False), file=r)
        texte = corps["messages"][0]["content"]
        question = re.search(r"Question : (.*)", texte).group(1)
        print(json.dumps({"model": corps["model"],
                          "system": corps.get("system"),
                          "format": corps.get("output_config", {}).get("format"),
                          "question": question,
                          "extraits": re.findall(r"^\[([\w-]+)\]", texte, re.M)},
                         ensure_ascii=False), file=sys.stderr, flush=True)
        hors = NON.get(question, [])
        verdict = {"hors_extraits": hors, "fidele": not hors}
        if os.environ.get("REJOUER"):  # vrais verdicts enregistrés
            verdict = VRAIS[question]
        r = {"id": "msg_local", "type": "message", "role": "assistant",
             "model": corps["model"], "stop_reason": "end_turn",
             "stop_sequence": None,
             "content": [{"type": "text",
                          "text": json.dumps(verdict, ensure_ascii=False)}],
             "usage": {"input_tokens": 250, "output_tokens": 20}}
        b = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
