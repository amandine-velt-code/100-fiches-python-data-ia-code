import anthropic
from outils_labo import decrire, taux_echec

SYSTEME = """Tu aides un service de séquençage.
Deux phrases au plus. Chaque chiffre vient d'un
outil, sinon dis que tu ne sais pas.
Tu ne modifies rien."""


def repondre(question, client=None, max_iter=6):
    """L'agent de la fiche 76 ; renvoie sa trace."""
    client = client or anthropic.Anthropic()
    runner = client.beta.messages.tool_runner(
        model="claude-opus-5-6", max_tokens=16000,
        system=SYSTEME, tools=[decrire, taux_echec],
        max_iterations=max_iter,     # garde-fou
        messages=[{"role": "user",
                   "content": question}])
    t = {"question": question, "tours": 0,
         "jetons": 0, "appels": [], "resultats": [],
         "erreurs": 0}
    for rep in runner:
        t["tours"] += 1
        t["jetons"] += (rep.usage.input_tokens
                        + rep.usage.output_tokens)
        t["arret"] = rep.stop_reason
        if rep.stop_reason != "tool_use":
            break                 # réponse finale
        res = runner.generate_tool_call_response()
        for b, r in zip([b for b in rep.content
                         if b.type == "tool_use"],
                        res["content"]):
            t["appels"].append([b.name, b.input])
            t["resultats"].append(r["content"])
            t["erreurs"] += bool(r.get("is_error"))
    t["reponse"] = "".join(
        b.text for b in rep.content
        if b.type == "text")
    return t
