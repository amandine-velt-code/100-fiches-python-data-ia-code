import anthropic
from pydantic import BaseModel

class Verdict(BaseModel):  # la grille, imposée
    remarque: str   # la justification d'abord
    repond: bool    # répond à la question posée
    fondee: bool    # tout vient des résultats

GRILLE = """Tu notes la réponse d'un agent.
repond : elle répond à la question posée.
fondee : chaque fait ou chiffre de la réponse
figure dans les résultats d'outils fournis."""
client = anthropic.Anthropic()  # ANTHROPIC_API_KEY
def juger(x):        # x : une ligne de la trace
    outils = list(zip(x.appels, x.resultats))
    return client.messages.parse(
        model="claude-opus-5-6", max_tokens=2000,
        system=GRILLE, output_format=Verdict,
        messages=[{"role": "user", "content":
            f"Question : {x.question}\n"
            f"Appels et résultats : {outils}\n"
            f"Réponse : {x.reponse}"}],
    ).parsed_output.model_dump()
