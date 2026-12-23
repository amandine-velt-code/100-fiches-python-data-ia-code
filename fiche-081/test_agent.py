import pytest
from agent import repondre
from faux_modele import Serveur, outil, texte

@pytest.fixture
def m():             # faux modèle local, port 8885
    s = Serveur(8885)
    yield s          # script : une liste par tour
    s.arreter()

def taux(e):         # appel d'outil simulé
    return outil("taux_echec", equipe=e)

def test_bons_arguments(m):
    m.script = [[taux("Plantes")], [texte("8,9 %")]]
    t = repondre("Plantes ?", m.client)
    assert t["appels"] == [["taux_echec",
                            {"equipe": "Plantes"}]]
    # le vrai résultat de l'outil, rendu au modèle
    assert "8.9 %" in str(m.recus[1]["messages"])

def test_erreur_rattrapee(m):
    m.script = [[taux("plantes")],  # mal écrit
                [taux("Plantes")], [texte("8,9 %")]]
    t = repondre("Plantes ?", m.client)
    assert t["erreurs"] == 1
    assert t["arret"] == "end_turn"

def test_arret_a_max_iterations(m):
    m.script = [[outil("decrire")]] * 9  # sans fin
    t = repondre("Décris", m.client, max_iter=3)
    assert t["tours"] == len(m.recus) == 3
    assert t["arret"] == "tool_use"    # inachevé

def test_action_non_autorisee(m):
    m.script = [[outil("relancer", ident="E01518")],
                [texte("Je ne peux pas.")]]
    with pytest.warns(UserWarning,  # outil absent
                      match="relancer"):
        t = repondre("Relance E01518", m.client)
    assert t["appels"][0][0] == "relancer"  # tracé
    assert "not found" in t["resultats"][0]
