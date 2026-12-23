"""Serveur MCP (FastMCP, stdio) qui expose EXACTEMENT les outils de
outils_labo.py : mêmes fonctions, mêmes noms, mêmes descriptions.
Sert à les faire appeler par le vrai modèle (appeler_claude.sh, sur
l'hôte, via claude -p). Repris de la fiche 76 (même méthode).
Non imprimé dans la fiche. Lancer depuis code/ : python serveur_mcp.py"""
import functools

from anthropic.lib.tools import ToolError
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError as ErreurMCP

import outils_labo

mcp = FastMCP("labo")


def exposer(outil):
    """Enregistre un outil @beta_tool comme outil MCP."""
    @functools.wraps(outil.func)
    def f(*args, **kwargs):
        try:
            return outil.func(*args, **kwargs)
        except ToolError as e:  # même message d'erreur
            raise ErreurMCP(str(e)) from None
    mcp.tool(f, name=outil.name, output_schema=None,
             description=outil.description)


for outil in (outils_labo.decrire, outils_labo.taux_echec):
    exposer(outil)

if __name__ == "__main__":
    mcp.run(show_banner=False)  # stdio
