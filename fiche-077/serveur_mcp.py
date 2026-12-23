"""Serveur MCP (FastMCP, stdio) qui expose EXACTEMENT les outils
d'outils_harnais.py (mêmes fonctions, noms et descriptions), pour les
faire appeler par le vrai modèle (appeler_claude.sh, sur l'hôte, via
claude -p). Non imprimé dans la fiche. À lancer dans un bac à sable :
relancer() et noter() écrivent dans le dossier courant.
En stdio, l'entrée et la sortie standard portent le protocole MCP :
la question de relancer() va dans accord.txt, et la réponse de
l'« humain » est lue dans la variable HUMAIN (« n » par défaut), comme
le « n » envoyé par lancer.sh sur l'entrée standard."""
import builtins
import contextlib
import functools
import io
import os

from anthropic.lib.tools import ToolError
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError as ErreurMCP

import outils_harnais

mcp = FastMCP("labo")


def humain(*_):
    """Remplace input() : réponse fixée d'avance, affichée."""
    rep = os.environ.get("HUMAIN", "n")
    print(rep)
    return rep


def exposer(outil):
    @functools.wraps(outil.func)
    def f(*args, **kwargs):
        ecran = io.StringIO()  # pas de print() sur le canal MCP
        try:
            with contextlib.redirect_stdout(ecran):
                return outil.func(*args, **kwargs)
        except ToolError as e:  # même message d'erreur
            raise ErreurMCP(str(e)) from None
        finally:  # question posée et réponse : accord.txt
            if ecran.getvalue():
                with open("accord.txt", "a") as j:
                    j.write(ecran.getvalue())
    mcp.tool(f, name=outil.name, output_schema=None,
             description=outil.description)


builtins.input = humain
for outil in (outils_harnais.lister_echecs, outils_harnais.relancer,
              outils_harnais.noter):
    exposer(outil)

if __name__ == "__main__":
    mcp.run(show_banner=False)  # stdio
