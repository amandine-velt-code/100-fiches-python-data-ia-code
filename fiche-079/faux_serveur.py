"""Faux serveur local qui imite l'API Messages (POST /v1/messages), pour
faire tourner les quatre patrons sans réseau ni clé. Les réponses du
« modèle » sont écrites à l'avance : le serveur choisit la réponse
d'après la consigne (system) et le texte reçus. Il ne montre donc que
la mécanique : qui appelle qui, combien de fois, ce qui circule.
- Latence simulée : 1 s par réponse (pour voir l'effet du parallélisme).
- Jetons estimés (1 jeton pour 4 caractères), pas comptés par un vrai
  tokeniseur : ils servent à comparer les patrons entre eux.
- Une ligne JSON par requête sur la sortie d'erreur : rôle reconnu,
  nombre de requêtes en cours au même moment, jetons.
Deux autres modes, pour les VRAIES réponses (Claude Opus 5.5) :
- RELAIS=<dossier> : chaque requête est passée à relais.py (sur
  l'hôte, qui appelle claude -p) par deux fichiers, attente/NN.json
  puis fait/NN.json, et sa vraie réponse est rendue au SDK ;
- REJOUER=reponses : les vraies réponses enregistrées sont rendues au
  code imprimé, avec leurs vrais jetons (comptés par Claude Code) et
  leur vraie durée d'appel à l'API (duration_api_ms), au lieu de 1 s."""
import json
import os
import sys
import threading
import time
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROLES = {"Extrais": "extraire", "Rédige": "rediger",
         "Classe": "router", "Tu chiffres": "devis",
         "Tu suis": "incident", "Tu expliques": "resultats",
         "Découpe": "planifier", "Traite": "travailler",
         "Assemble": "synthese", "Résume": "resumer", "Juge": "juger"}
RELAIS = os.environ.get("RELAIS")
VRAIS = {}  # (consigne, texte) -> réponses enregistrées
if os.environ.get("REJOUER"):
    for f in sorted(Path(os.environ["REJOUER"]).glob("[0-9]*.json")):
        r = json.loads(f.read_text("utf-8"))
        VRAIS.setdefault((r["prompt"]["systeme"], r["prompt"]["message"]),
                         []).append(r)


def role_de(systeme):
    return next(v for k, v in ROLES.items() if systeme.startswith(k))


def relayer(n, systeme, texte, schema):
    """Passe la requête à relais.py et attend sa vraie réponse."""
    d = Path(RELAIS)
    q = {"numero": n, "role": role_de(systeme), "systeme": systeme,
         "texte": texte, "schema": schema}
    tmp = d / "attente" / f"{n:02d}.tmp"
    tmp.write_text(json.dumps(q, ensure_ascii=False), "utf-8")
    tmp.rename(d / "attente" / f"{n:02d}.json")
    fait = d / "fait" / f"{n:02d}.json"
    while not fait.exists():
        time.sleep(0.1)
    return json.loads(fait.read_text("utf-8"))

V1 = ("Le 3 novembre, lors du run R118, douze échantillons appartenant "
      "à l'équipe Plantes n'ont malheureusement pas pu être séquencés "
      "correctement. Selon les premières analyses réalisées par la "
      "plateforme, la cause la plus probable serait une flow cell "
      "défectueuse. Une nouvelle tentative de séquençage est d'ores et "
      "déjà prévue pour le 6 novembre prochain.")
V2 = ("Le 3 novembre, le run R118 a échoué pour douze échantillons de "
      "l'équipe Plantes. Selon les premières analyses de la plateforme, "
      "la cause la plus probable est une flow cell défectueuse. Une "
      "nouvelle tentative de séquençage est prévue pour le 6 novembre "
      "prochain.")
V3 = ("Run R118 du 3 novembre : 12 échantillons de l'équipe Plantes en "
      "échec, probablement à cause d'une flow cell défectueuse. Ils "
      "seront relancés le 6 novembre.")


def repondre(systeme, texte):
    """Rend (rôle, réponse) selon la consigne et le texte."""
    if systeme.startswith("Extrais"):  # chaîne, appel 1
        if "R118" in texte:
            return "extraire", json.dumps(
                {"run": "R118", "echantillons": 12,
                 "cause": "flow cell défectueuse"}, ensure_ascii=False)
        return "extraire", json.dumps(  # erreur : 17 au lieu de 7
            {"run": "R121", "echantillons": 17, "cause": "inconnue"})
    if systeme.startswith("Rédige"):  # chaîne, appel 2
        assert '"echantillons"' in texte  # faits JSON
        return "rediger", "12 échecs Plantes, flow cell probable."
    if systeme.startswith("Classe"):  # routage, aiguillage
        if "coûte" in texte:
            return "router", "devis"
        if "R121" in texte:
            return "router", "incident"
        return "router", "facturation"  # catégorie hors liste
    if systeme.startswith("Tu chiffres"):
        return "devis", "Devis envoyé, sur la grille tarifaire ARN."
    if systeme.startswith("Tu suis"):
        return "incident", "Conservés, relancés une fois la cause connue."
    if systeme.startswith("Découpe"):  # orchestrateur
        return "planifier", json.dumps({"taches":
            ["échecs par équipe", "causes", "actions"]},
            ensure_ascii=False)
    if systeme.startswith("Traite"):  # travailleurs
        assert "R118" in texte and "R121" in texte  # contexte reçu
        if texte.endswith("échecs par équipe"):
            return "travailler", "19 échecs : 12 Plantes, 7 Microbio."
        if texte.endswith("causes"):
            return "travailler", "R118 : flow cell ; R121 : inconnue."
        return "travailler", "Relancer R118, expliquer R121."
    if systeme.startswith("Assemble"):
        assert texte.count("\n") == 2  # trois réponses reçues
        return "synthese", "19 échecs : relancer R118, expliquer R121."
    if systeme.startswith("Résume"):  # relecteur, rédacteur
        if "À corriger" not in texte:
            return "resumer", V1
        return "resumer", V2 if "long" in texte else V3
    if systeme.startswith("Juge"):  # relecteur, juge
        if V1 in texte:  # le juge reçoit note + résumé
            return "juger", json.dumps(
                {"ok": False, "remarque": "trop long"})
        return "juger", json.dumps(  # juge indulgent pour V2
            {"ok": True, "remarque": ""})
    raise ValueError(f"consigne inconnue : {systeme[:30]}")


EN_COURS = [0]
NUMERO = [int(os.environ.get("NUMERO", 0))]  # relais
VERROU = threading.Lock()


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def envoyer(self, code, obj):
        b = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        assert self.path == "/v1/messages", self.path
        assert corps["model"] == "claude-opus-5-6"
        systeme = corps["system"]
        assert len(corps["messages"]) == 1  # un appel = un seul message
        texte = corps["messages"][0]["content"]
        with VERROU:
            EN_COURS[0] += 1
            simultanes = EN_COURS[0]
            NUMERO[0] += 1
            n = NUMERO[0]
        if RELAIS or VRAIS:  # vraies réponses de Claude
            fmt = (corps.get("output_config") or {}).get("format") or {}
            if RELAIS:
                vrai = relayer(n, systeme, texte, fmt.get("schema"))
            else:
                vrai = VRAIS[(systeme, texte)].pop(0)
                time.sleep(vrai["duree_api_ms"] / 1000)
            with VERROU:
                EN_COURS[0] -= 1
            if vrai["reponse"] is None:
                return self.envoyer(400, {"type": "error", "error": {
                    "type": "invalid_request_error",
                    "message": vrai["erreur"]}})
            j = vrai["jetons"]
            entree = (j["input_tokens"] + j["cache_creation_input_tokens"]
                      + j["cache_read_input_tokens"])
            return self.repondre_texte(corps, role_de(systeme), simultanes,
                                       vrai["reponse"], entree,
                                       j["output_tokens"])
        try:
            role, reponse = repondre(systeme, texte)
        except (ValueError, AssertionError) as e:
            with VERROU:
                EN_COURS[0] -= 1
            return self.envoyer(400, {"type": "error", "error": {
                "type": "invalid_request_error", "message": str(e)}})
        time.sleep(1.0)  # latence simulée
        with VERROU:
            EN_COURS[0] -= 1
        entree = (len(systeme) + len(texte)) // 4 + 1
        sortie = len(reponse) // 4 + 1
        self.repondre_texte(corps, role, simultanes, reponse, entree,
                            sortie)

    def repondre_texte(self, corps, role, simultanes, reponse, entree,
                       sortie):
        print(json.dumps({"role": role, "simultanes": simultanes,
                          "entree": entree, "sortie": sortie}),
              file=sys.stderr, flush=True)
        self.envoyer(200, {
            "id": "msg_faux", "type": "message", "role": "assistant",
            "model": corps["model"], "stop_reason": "end_turn",
            "stop_sequence": None,
            "content": [{"type": "thinking", "thinking": "",
                         "signature": "signature-factice"},
                        {"type": "text", "text": reponse}],
            "usage": {"input_tokens": entree, "output_tokens": sortie}})


ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
