import pytest

from analyse.mesures import (
    en_cm, lire_hauteurs, moyenne)


def test_moyenne_fixture(hauteurs):
    # hauteurs vient de conftest.py
    assert moyenne(hauteurs) == pytest.approx(53.9)


def test_moyenne_liste_vide():
    with pytest.raises(ValueError, match="vide"):
        moyenne([])


@pytest.mark.parametrize(
    ("valeur", "unite", "attendu"),
    [(453, "mm", 45.3), (45.3, "cm", 45.3),
     (0.453, "m", 45.3)],
)
def test_en_cm(valeur, unite, attendu):
    resultat = en_cm(valeur, unite)
    assert resultat == pytest.approx(attendu)


def test_lire_hauteurs(tmp_path):
    # tmp_path : fixture fournie par pytest
    # « / » assemble un chemin (fiche 11)
    fichier = tmp_path / "releves.csv"
    fichier.write_text(
        "plante,hauteur_cm\nP01,42.5\n",
        encoding="utf-8")
    assert lire_hauteurs(fichier) == [42.5]
