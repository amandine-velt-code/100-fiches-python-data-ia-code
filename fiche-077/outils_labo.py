import pandas as pd
from anthropic import beta_tool
from anthropic.lib.tools import ToolError

DF = pd.read_csv("echantillons.csv")
EQUIPES = sorted(DF.equipe.unique())


@beta_tool
def decrire() -> str:
    """Taille du fichier et noms des équipes.
    À appeler en premier."""
    return (f"{len(DF)} échantillons ; équipes : "
            + ", ".join(EQUIPES))


@beta_tool
def taux_echec(equipe: str) -> str:
    """Part des échantillons en échec, en %.

    Args:
        equipe: nom exact (cf. decrire) ou "toutes"
    """
    if equipe == "toutes":
        d = DF
    elif equipe in EQUIPES:
        d = DF[DF.equipe == equipe]
    else:
        raise ToolError(          # erreur lisible
            f"équipe inconnue : {equipe!r} ;"
            f" choisir parmi {EQUIPES}")
    taux = (d.resultat == "échec").mean() * 100
    return f"{taux:.1f} % ({len(d)} échantillons)"
