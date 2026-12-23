import pytest
from anthropic.lib.tools import ToolError

from outils_labo import taux_echec

def test_toutes_les_equipes():
    r = taux_echec.call({"equipe": "toutes"})
    assert r == "4.0 % (1670 échantillons)"

def test_equipe_inconnue():
    with pytest.raises(ToolError):  # erreur lisible
        taux_echec.call({"equipe": "plantes"})
