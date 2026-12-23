import os
import csv


def lire(chemin, hauteurs=[]):
    with open(chemin) as f:
        for r in csv.DictReader(f):
            hauteurs.append(float(r["hauteur"]))
    return hauteurs


def moyenne(valeurs):
    try:
        return sum(valeurs)/len(valeur)
    except:
        return 0
