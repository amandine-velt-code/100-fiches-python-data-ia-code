# app.py, lui, est relu pour chaque visiteur
from calculs import charger
d = charger("echantillons.csv")
liste = sorted(d["mois_rendu"].dropna().unique(),
               reverse=True)[:-1]  # hors 1er mois
equipes = sorted(d["equipe"].unique())
