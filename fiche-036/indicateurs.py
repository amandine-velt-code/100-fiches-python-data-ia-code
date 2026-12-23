import pandas as pd

d = pd.read_csv("echantillons.csv",
                parse_dates=["recu", "rendu"])
# rendu vide = échantillon encore en attente
d["delai"] = (d["rendu"] - d["recu"]).dt.days
# date -> texte "2026-11", pour choisir un mois
d["mois_recu"] = d["recu"].dt.strftime("%Y-%m")
d["mois_rendu"] = d["rendu"].dt.strftime("%Y-%m")

def indicateurs(d, mois):
    """Les 3 indicateurs d'un mois "AAAA-MM"."""
    recus = d[d["mois_recu"] == mois]
    # délai et échecs : sur les échantillons
    # RENDUS ce mois (voir les pièges)
    rendus = d[d["mois_rendu"] == mois]
    med = rendus["delai"].median()
    # True = 1, False = 0 : moyenne = proportion
    echec = rendus["resultat"].eq("échec").mean()
    return {"reçus": len(recus),
            "délai médian (j)": med,
            "échecs (%)": round(100 * echec, 1)}

nov = indicateurs(d, "2026-11")
octo = indicateurs(d, "2026-10")
# objectifs fixés avec les lecteurs
objectif = {"délai médian (j)": 10,
            "échecs (%)": 5}
# une ligne par indicateur, ALERTE si > objectif
for nom, v in nov.items():
    o = objectif.get(nom)
    etat = "" if o is None else (
        "  ok" if v <= o else "  ALERTE")
    o_txt = "—" if o is None else o
    print(f"{nom:<17}{v:>6g}  (oct. {octo[nom]:g},"
          f" objectif {o_txt}){etat}")
en_attente = d["rendu"].isna().sum()
print("en attente au 30/11 :", en_attente)
