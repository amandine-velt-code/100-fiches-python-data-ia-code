# app.py, lui, est relu pour chaque visiteur
from calculs import charger

ech = charger("echantillons.csv")
liste = sorted(ech["mois_rendu"].dropna().unique(),
               reverse=True)[:-1]  # hors 1er mois
equipes = sorted(ech["equipe"].unique())
