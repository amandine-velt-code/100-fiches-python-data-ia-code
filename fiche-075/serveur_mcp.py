"""Serveur MCP (FastMCP, stdio) qui expose EXACTEMENT les outils
d'outils.py : mêmes fonctions, mêmes noms, mêmes descriptions, mêmes
schémas d'arguments ; une exception est renvoyée comme dans agent.py
(« erreur : KeyError('p12') », signalée comme erreur). Sert à les faire
appeler par le vrai modèle (appeler_claude.sh, sur l'hôte, via
claude -p). Non imprimé dans la fiche. Lancer depuis code/."""
import inspect

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from outils import FONCTIONS, OUTILS

mcp = FastMCP("parcelles")
TYPES = {"string": str}


def exposer(spec):
    fonction = FONCTIONS[spec["name"]]

    def f(**kwargs):
        try:
            return str(fonction(**kwargs))  # comme agent.py
        except Exception as e:
            raise ToolError(f"erreur : {e!r}") from None
    # arguments déclarés d'après le schéma d'outils.py
    types = {k: TYPES[v["type"]] for k, v in
             spec["input_schema"]["properties"].items()}
    f.__signature__ = inspect.Signature(
        [inspect.Parameter(k, inspect.Parameter.KEYWORD_ONLY,
                           annotation=t) for k, t in types.items()],
        return_annotation=str)
    f.__annotations__ = types | {"return": str}
    mcp.tool(f, name=spec["name"], description=spec["description"],
             output_schema=None)


for spec in OUTILS:
    exposer(spec)

if __name__ == "__main__":
    mcp.run(show_banner=False)  # stdio
