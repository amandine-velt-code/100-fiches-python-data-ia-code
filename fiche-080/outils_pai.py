import pandas as pd
from pydantic_ai import ModelRetry, RunContext

Ctx = RunContext[pd.DataFrame]  # ctx.deps = df

def decrire(ctx: Ctx) -> str:
    """Taille du fichier et noms des équipes.
    À appeler en premier."""
    df = ctx.deps
    return (f"{len(df)} échantillons ; équipes : "
            + ", ".join(sorted(df.equipe.unique())))

def taux_echec(ctx: Ctx, equipe: str) -> str:
    """Part des échantillons en échec, en %.

    Args:
        equipe: nom exact (cf. decrire) ou "toutes"
    """
    df = ctx.deps
    equipes = sorted(df.equipe.unique())
    if equipe == "toutes":
        d = df
    elif equipe in equipes:
        d = df[df.equipe == equipe]
    else:  # renvoyé au modèle, qui réessaie
        raise ModelRetry(
            f"équipe inconnue : {equipe!r} ;"
            f" choisir parmi {equipes}")
    taux = (d.resultat == "échec").mean() * 100
    return f"{taux:.1f} % ({len(d)} échantillons)"
