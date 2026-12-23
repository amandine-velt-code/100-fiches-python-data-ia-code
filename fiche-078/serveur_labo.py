from pathlib import Path
import pandas as pd
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

ICI = Path(__file__).parent  # chemin absolu
DF = pd.read_csv(ICI / "echantillons.csv")
EQUIPES = sorted(DF.equipe.unique())
mcp = FastMCP("labo")

@mcp.tool(annotations={"readOnlyHint": True})
def taux_echec(equipe: str) -> str:
    """Part des échantillons en échec, en %.

    Args:
        equipe: nom exact d'équipe, ou "toutes"
    """
    if equipe == "toutes":
        d = DF
    elif equipe in EQUIPES:
        d = DF[DF.equipe == equipe]
    else:
        raise ToolError(            # erreur lisible
            f"équipe inconnue : {equipe!r} ;"
            f" choisir parmi {EQUIPES}")
    taux = (d.resultat == "échec").mean() * 100
    return f"{taux:.1f} % ({len(d)} échantillons)"

@mcp.resource("labo://equipes")  # lue par l'appli
def equipes() -> str:
    """Les équipes, une par ligne."""
    return "\n".join(EQUIPES)

@mcp.prompt  # choisi par l'utilisateur
def bilan(equipe: str) -> str:
    """Demande type : bilan d'une équipe."""
    return f"Fais le bilan des échecs de {equipe}."

if __name__ == "__main__":
    mcp.run()  # stdio par défaut
