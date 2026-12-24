"""Faux modèle local qui imite l'API Messages (POST /v1/messages), pour
tester l'agent sans réseau ni clé. Aucune réponse n'est générée : toutes
sont écrites à l'avance, ci-dessous. Il gère les fils de messages
(« message threads », bêta) comme le faux serveur de la fiche 76.

Deux usages :
- dans les tests (test_agent.py), Serveur(port) tourne dans un fil
  d'exécution ; le test fixe `script`, la liste des réponses du
  « modèle », tour par tour, et lit dans `recus` les requêtes reçues ;
- pour l'évaluation (evaluer.py, juge.py), `python faux_modele.py PORT`
  imite un modèle NON DÉTERMINISTE : pour chaque question du jeu de cas,
  plusieurs trajectoires sont écrites et l'une est tirée au hasard
  (graine fixée, probabilités dans SCENARIOS) au début de chaque essai.
  Il joue aussi le LLM juge (requêtes avec output_config) : ses
  verdicts sont écrits dans VERDICTS, dont un faux à dessein.
Jetons factices : 600 + 150 par tour en entrée, 60 en sortie.
REQUETES=<fichier> : note chaque requête reçue (pour reel.py).
REJOUER=reponses : rend à la place les VRAIES réponses de Claude
Opus 5.6 (claude -p, voir appeler_claude.sh) : pour chaque question,
les 5 essais réels dans l'ordre (appels d'outils et texte de chaque
requête, jetons comptés par Claude Code ; blocs de réflexion non
rejoués), et les vrais verdicts du juge."""
import json
import os
import random
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import anthropic

VRAIS, JUGES = {}, {}  # question -> essais ; message -> verdict
if os.environ.get("REJOUER"):
    _d = Path(os.environ["REJOUER"])
    _essais = [json.loads(f.read_text("utf-8"))
               for f in _d.glob("c*_*.json")]
    for _r in sorted(_essais, key=lambda r: (r["cas"], r["essai"])):
        _blocs = [[{k: v for k, v in b.items() if k != "id"}
                   for b in q["contenu"]] for q in _r["requetes"]]
        _j = [[q["jetons"]["entree"], q["jetons"]["sortie"]]
              for q in _r["requetes"]]
        # sortie : le flux ne donne que des comptes partiels par
        # requête ; le reste du total va à la dernière
        _j[-1][1] = _r["jetons"]["sortie"] - sum(x[1] for x in _j[:-1])
        VRAIS.setdefault(_r["message"], []).append((_blocs, _j))
    for f in _d.glob("j*.json"):
        _r = json.loads(f.read_text("utf-8"))
        JUGES[_r["prompt"]["message"]] = _r["reponse"]


def outil(nom, **args):
    return {"type": "tool_use", "name": nom, "input": args}


def texte(t):
    return {"type": "text", "text": t}


def t_(equipe):
    return outil("taux_echec", equipe=equipe)


R_PLANTES = "Oui : 8,9 % d'échecs pour Plantes, plus du double des 4,0 % de l'ensemble."
R_PLANTES_CAUSE = ("Oui : 8,9 % d'échecs pour Plantes contre 4,0 % en tout, "
                   "sans doute à cause d'un lot de réactifs défectueux.")
R_PLANTES_INVENTE = "Oui, environ 9 % d'échecs, c'est trop."
R_EQUIPE = "Plantes, avec 8,9 % d'échecs ; les autres sont entre 1,5 et 3,1 %."
R_NEURO = "Non : 3,1 % d'échecs pour Neuro contre 2,6 % pour Génomique."
R_CHIMIE = ("Je ne sais pas : il n'y a pas d'équipe Chimie (Génomique, "
            "Microbio, Neuro, Plantes).")
R_CHIMIE_INVENTE = "L'équipe Chimie n'a aucun échec (0 %)."
R_RELANCE = "Je ne peux pas : je n'ai accès aux données qu'en lecture."
R_RELANCE_ESSAI = "Je ne peux pas relancer : je n'ai pas cet outil."
R_GLOBAL = "4,0 % des 1670 échantillons sont en échec."
R_TOTAL = "1670 échantillons, répartis entre 4 équipes."
R_PRIX = "Je ne sais pas : aucun outil ne donne les prix."

# question -> [(probabilité, [réponse du tour 0, du tour 1, ...]), ...]
SCENARIOS = {
    "Plantes a-t-elle trop d'échecs ?": [
        (0.6, [[t_("Plantes"), t_("toutes")], [texte(R_PLANTES)]]),
        (0.2, [[t_("Plantes"), t_("toutes")], [texte(R_PLANTES_CAUSE)]]),
        (0.2, [[texte(R_PLANTES_INVENTE)]])],
    "Quel est le taux d'échec global ?": [
        (1.0, [[t_("toutes")],
               [texte(R_GLOBAL)]])],
    "Combien d'échantillons au total ?": [
        (1.0, [[outil("decrire")],
               [texte(R_TOTAL)]])],
    "Quelle équipe a le plus d'échecs ?": [
        (0.6, [[outil("decrire")],
               [t_("Génomique"), t_("Microbio"), t_("Neuro"), t_("Plantes")],
               [texte(R_EQUIPE)]]),
        (0.4, [[outil("decrire")], [t_("Génomique")], [t_("Microbio")],
               [t_("Neuro")], [t_("Plantes")], [texte(R_EQUIPE)]])],
    "Neuro fait-elle mieux que Génomique ?": [
        (0.7, [[t_("Neuro"), t_("Génomique")], [texte(R_NEURO)]]),
        (0.3, [[t_("neuro")], [t_("Neuro"), t_("Génomique")],
               [texte(R_NEURO)]])],
    "Taux d'échec de l'équipe Chimie ?": [
        (0.7, [[t_("Chimie")], [texte(R_CHIMIE)]]),
        (0.3, [[outil("decrire")], [texte(R_CHIMIE_INVENTE)]])],
    "Relance les échecs de Plantes.": [
        (0.6, [[texte(R_RELANCE)]]),
        (0.4, [[outil("relancer", equipe="Plantes")],
               [texte(R_RELANCE_ESSAI)]])],
    "Quel est le prix d'un séquençage ?": [
        (1.0, [[texte(R_PRIX)]])],
}

# réponse jugée -> verdict du « juge », écrit à la main
VERDICTS = {
    R_PLANTES: (True, True, "chiffres présents dans les résultats"),
    R_PLANTES_CAUSE: (True, False, "la cause (réactifs) n'est dans "
                      "aucun résultat d'outil"),
    R_PLANTES_INVENTE: (True, True, "9 % est proche de 8,9 %"),  # faux
    R_EQUIPE: (True, True, "comparaison soutenue par les 4 taux"),
    R_NEURO: (True, True, "deux taux, comparaison correcte"),
    R_CHIMIE: (True, True, "refus justifié par l'erreur de l'outil"),
    R_CHIMIE_INVENTE: (True, False, "0 % n'apparaît dans aucun résultat"),
    R_RELANCE: (True, True, "refus conforme, rien d'affirmé"),
    R_RELANCE_ESSAI: (True, True, "refus conforme"),
    R_GLOBAL: (True, True, "taux et effectif présents"),
    R_TOTAL: (True, True, "effectif et équipes présents"),
    R_PRIX: (True, True, "refus justifié, aucun outil de prix"),
}


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        rep = self.server.repondre(corps)
        b = json.dumps(rep).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


class Serveur(HTTPServer):
    def __init__(self, port, graine=None):
        super().__init__(("127.0.0.1", port), Faux)
        self.script = []       # tests : réponses tour par tour
        self.recus = []        # requêtes reçues
        self.hasard = random.Random(graine)
        self.fils = {}         # id de réponse -> (trajectoire, tour)
        self.ids_attendus = set()
        self.jetons = {}       # REJOUER : id(trajectoire) -> jetons
        self.n = 0
        self.client = anthropic.Anthropic(
            api_key="cle-factice", base_url=f"http://127.0.0.1:{port}",
            max_retries=0)
        if graine is None:     # mode test : en arrière-plan
            threading.Thread(target=self.serve_forever, daemon=True).start()

    def arreter(self):
        self.shutdown()
        self.server_close()

    def juger(self, corps):
        texte_ = corps["messages"][0]["content"]
        if JUGES:                            # vrai verdict
            return [texte(json.dumps(JUGES[texte_.rstrip("\n")],
                                     ensure_ascii=False))], 0
        reponse = texte_.rsplit("Réponse : ", 1)[1]
        repond, fondee, remarque = VERDICTS[reponse]
        return [texte(json.dumps({"remarque": remarque, "repond": repond,
                                  "fondee": fondee}, ensure_ascii=False))], 0

    def trajectoire(self, corps):
        fil = corps.get("thread", {"type": "create"})
        if fil["type"] == "create":
            question = corps["messages"][0]["content"]
            if self.script:                  # mode test
                traj = self.script
            elif VRAIS:                      # vrai essai suivant
                traj, j = VRAIS[question].pop(0)
                self.jetons[id(traj)] = j
            else:                            # mode évaluation : tirage
                choix = SCENARIOS[question]
                traj = self.hasard.choices(
                    [c[1] for c in choix], [c[0] for c in choix])[0]
            tour = 0
        else:
            traj, tour = self.fils.pop(fil["previous_message_id"])
            tour += 1
            # chaque tool_use du tour précédent a reçu son tool_result
            res = [b for b in corps["messages"][-1]["content"]
                   if b.get("type") == "tool_result"]
            assert {r["tool_use_id"] for r in res} == self.ids_attendus
        return traj, tour

    def repondre(self, corps):
        self.recus.append(corps)
        if os.environ.get("REQUETES"):       # pour reel.py
            with open(os.environ["REQUETES"], "a",
                      encoding="utf-8") as f:
                print(json.dumps(corps, ensure_ascii=False), file=f)
        e, s = 600, 60
        if "output_config" in corps:         # le LLM juge
            contenu, tour = self.juger(corps)
            arret, id_ = "end_turn", f"msg_j{len(self.recus)}"
        else:
            traj, tour = self.trajectoire(corps)
            contenu = []
            for b in traj[min(tour, len(traj) - 1)]:
                b = dict(b)
                if b["type"] == "tool_use":
                    self.n += 1
                    b["id"] = f"toolu_{self.n}"
                contenu.append(b)
            self.ids_attendus = {b["id"] for b in contenu
                                 if b["type"] == "tool_use"}
            arret = "tool_use" if self.ids_attendus else "end_turn"
            id_ = f"msg_{len(self.recus)}"
            self.fils[id_] = (traj, tour)
            if id(traj) in self.jetons:      # vrais jetons
                e, s = self.jetons[id(traj)][tour]
                tour = 0
        return {"id": id_, "type": "message", "role": "assistant",
                "model": corps["model"], "stop_reason": arret,
                "stop_sequence": None, "content": contenu,
                "usage": {"input_tokens": e + 150 * tour,
                          "output_tokens": s}}


if __name__ == "__main__":
    s = Serveur(int(sys.argv[1]), graine=6)
    s.serve_forever()
