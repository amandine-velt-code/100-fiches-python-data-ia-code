from pathlib import Path
from anthropic import beta_tool
from anthropic.lib.tools import ToolError
from outils_labo import DF  # fiche 76

NOTES = Path("memoire.md")  # mémoire longue
ECHECS = DF[DF.resultat == "échec"]

@beta_tool
def lister_echecs(equipe: str) -> str:
    """Nombre d'échecs et les 3 plus récents."""
    d = ECHECS[ECHECS.equipe == equipe]
    if d.empty:
        raise ToolError(f"{equipe!r} sans échec")
    ids = ", ".join(d.id.tail(3))  # résultat court
    return f"{len(d)} échecs ; derniers : {ids}"

@beta_tool
def relancer(ident: str) -> str:
    """Relance un échantillon en échec.
    ÉCRIT : demande l'accord d'un humain."""
    if ident not in set(ECHECS.id):  # validation
        raise ToolError(f"{ident!r} pas en échec")
    print(f"Relancer {ident} ? [o/N]")
    if input().strip().lower() != "o":  # humain
        raise ToolError("refusé : ne pas retenter")
    with open("relances.csv", "a") as f:
        f.write(ident + "\n")  # l'action réelle
    return f"{ident} relancé"

@beta_tool
def noter(fait: str) -> str:
    """Ajoute un fait à la mémoire longue."""
    fait = " ".join(fait.split())[:200]  # 1 ligne
    with NOTES.open("a") as f:
        f.write(f"- {fait}\n".replace("<", "‹"))
    return "noté"
