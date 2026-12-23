"""Calculs sur les hauteurs de plantes."""
import csv

SEUIL_CM = 45.0          # constante du module


def moyenne(valeurs):
    if not valeurs:
        raise ValueError("liste vide")
    return sum(valeurs) / len(valeurs)


def en_cm(valeur, unite):
    facteurs = {"mm": 0.1, "cm": 1, "m": 100}
    return valeur * facteurs[unite]


def lire_hauteurs(chemin):
    with open(chemin, encoding="utf-8",
              newline="") as f:
        return [float(ligne["hauteur_cm"])
                for ligne in csv.DictReader(f)]
