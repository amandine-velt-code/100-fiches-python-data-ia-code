

def test_moins_99_ignore():
    # -99 = non mesuré : la souris est écartée
    df = souris(("T", 20.0, 25.0),
                ("T", 22.0, -99.0))
    assert gain_moyen(df)["T"] == pytest.approx(5.0)
