import pandas as pd
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.usage import UsageLimits

from outils_pai import decrire, taux_echec

SYSTEME = """Tu aides un service de séquençage.
Deux phrases au plus. Chaque chiffre vient d'un
outil, sinon dis que tu ne sais pas."""

class Verdict(BaseModel):  # la sortie attendue
    equipe: str
    taux: float            # % d'échecs
    trop_eleve: bool

agent = Agent(  # "fournisseur:modèle"
    "anthropic:claude-opus-5-6",
    instructions=SYSTEME,
    tools=[decrire, taux_echec],
    deps_type=pd.DataFrame,  # dépendance injectée
    output_type=Verdict,     # sortie validée
    model_settings={"max_tokens": 16000})

r = agent.run_sync(
    "Plantes a-t-elle trop d'échecs ?",
    deps=pd.read_csv("echantillons.csv"),
    usage_limits=UsageLimits(request_limit=6))
print(repr(r.output))  # un objet Verdict
print(r.usage.requests, "requêtes,",
      r.usage.tool_calls, "appels d'outils")
# trace complète : r.all_messages()
