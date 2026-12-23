"""Calculs du tableau de bord (fiche 36), sans
interface : ils se testent seuls."""
import pandas as pd

def charger(chemin):
    d = pd.read_csv(chemin,
                    parse_dates=["recu", "rendu"])
    d["delai"] = (d["rendu"] - d["recu"]).dt.days
    for c in ("recu", "rendu"):  # "2026-11"
        d[f"mois_{c}"] = d[c].dt.strftime("%Y-%m")
    return d

def indicateurs(d, mois):
    """Reçus du mois ; délai, échecs : rendus."""
    recus = d[d["mois_recu"] == mois]
    rendus = d[d["mois_rendu"] == mois]
    echec = rendus["resultat"].eq("échec").mean()
    return {"reçus": len(recus),
            "délai médian (j)":
                rendus["delai"].median(),
            "échecs (%)": round(100 * echec, 1),
            "n": len(rendus)}  # effectif

def precedent(mois):
    """"2026-11" -> "2026-10"."""
    return str(pd.Period(mois, freq="M") - 1)

def attentes(d, n=10):
    """Les n plus longues attentes, au jour des
    dernières données."""
    a = d[d["rendu"].isna()].copy()
    a["attente (j)"] = (d["rendu"].max()
                        - a["recu"]).dt.days
    a["recu"] = a["recu"].dt.strftime("%d/%m")
    cols = ["id", "equipe", "recu", "attente (j)"]
    return a.nlargest(n, "attente (j)")[cols]
