from analyse.mesures import moyenne


def test_moyenne():
    assert moyenne([40.0, 50.0]) == 45.0
