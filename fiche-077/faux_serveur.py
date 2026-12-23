"""Faux serveur local qui imite l'API Messages, pour tester harnais.py
sans réseau ni clé (même principe que la fiche 76). Il gère les fils de
messages (« message threads », bêta) : la 1re requête crée le fil
(historique, system et tools complets), les suivantes ne portent que les
nouveaux messages. Il vérifie aussi que la mémoire arrive dans le
premier message et que le cache (cache_control) est demandé à chaque
requête. Réponses du « modèle », écrites à la main :
1. lister_echecs("Plantes") ; 2. relancer("E01518") ;
3. noter(...) selon que la relance a été refusée ou faite ; 4. conclusion.
Jetons factices : le préfixe déjà vu est compté comme lu dans le cache.
Note sur la sortie d'erreur ce qu'il reçoit (une ligne JSON par requête)."""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer


def outil(id_, nom, entree):
    return {"type": "tool_use", "id": id_, "name": nom, "input": entree}


def scenario(tour, refuse):
    if tour == 0:
        return [outil("toolu_1", "lister_echecs", {"equipe": "Plantes"})]
    if tour == 1:
        return [outil("toolu_2", "relancer", {"ident": "E01518"})]
    if tour == 2:
        fait = ("Relance de E01518 refusée par l'opérateur."
                if refuse else
                "E01518 relancé avec l'accord de l'opérateur.")
        return [outil("toolu_3", "noter", {"fait": fait})]
    texte = ("Je n'ai rien relancé : l'opérateur a refusé E01518, le "
             "plus récent des 37 échecs de Plantes ; c'est noté."
             if refuse else "E01518 est relancé ; c'est noté.")
    return [{"type": "text", "text": texte}]


FILS = {}  # id de la dernière réponse -> historique complet
ETAT = {"refuse": True}


class Faux(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = json.loads(self.rfile.read(int(self.headers["content-length"])))
        assert "message-threads-2026-08-12" in self.headers["anthropic-beta"]
        assert corps["cache_control"] == {"type": "ephemeral"}  # fixe
        fil = corps["thread"]
        if fil["type"] == "create":
            assert "tools" in corps and "system" in corps
            assert [t["name"] for t in corps["tools"]] == [
                "lister_echecs", "relancer", "noter"]
            histo = list(corps["messages"])
            premier = histo[0]["content"]
            assert premier.startswith("<notes>\n- ") and "</notes>" in premier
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
        if tour == 2:  # réponse à relancer : refus ou relance faite
            ETAT["refuse"] = bool(resultats[0].get("is_error"))
        blocs = scenario(tour, ETAT["refuse"])
        contenu = [{"type": "thinking", "thinking": "",
                    "signature": "signature-factice"}] + blocs
        arret = "tool_use" if blocs[0]["type"] == "tool_use" else "end_turn"
        id_ = f"msg_{tour}"
        FILS[id_] = histo + [{"role": "assistant", "content": contenu}]
        usage = {"input_tokens": 20, "output_tokens": 60,
                 "cache_creation_input_tokens": 1200 if tour == 0 else 150,
                 "cache_read_input_tokens": 0 if tour == 0
                 else 1200 + 150 * (tour - 1)}
        r = {"id": id_, "type": "message", "role": "assistant",
             "model": corps["model"], "stop_reason": arret,
             "stop_sequence": None, "content": contenu, "usage": usage}
        b = json.dumps(r).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("request-id", f"req_77_{tour}")
        self.send_header("content-length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)


HTTPServer(("127.0.0.1", int(sys.argv[1])), Faux).serve_forever()
