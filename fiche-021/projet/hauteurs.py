"""Hauteurs des plants : lecture et moyenne."""

import csv
from pathlib import Path


def lire(chemin: Path) -> list[float]:
    """Lit la colonne hauteur d'un CSV."""
    with open(chemin, encoding="utf-8") as f:
        lignes = csv.DictReader(f)
        return [float(r["hauteur"]) for r in lignes]


def moyenne(valeurs: list[float]) -> float | None:
    """Moyenne, ou None si la liste est vide."""
    if not valeurs:
        return None
    return sum(valeurs) / len(valeurs)
