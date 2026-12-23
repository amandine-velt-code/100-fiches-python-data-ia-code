"""Tests de scripts/analyse.py (fiche 19)."""
import sys

sys.path.insert(0, "scripts")
from analyse import charger


def test_trois_campagnes_dans_l_ordre():
    d = charger()
    assert list(d.campagne.unique()) == [
        "2024", "2025", "2026"]


def test_pas_de_manquant_ni_de_negatif():
    d = charger()
    assert d.longueur_mm.notna().all()
    assert (d.longueur_mm > 0).all()


def test_deux_traitements_par_campagne():
    d = charger()
    n = d.groupby("campagne").traitement.nunique()
    assert (n == 2).all()
