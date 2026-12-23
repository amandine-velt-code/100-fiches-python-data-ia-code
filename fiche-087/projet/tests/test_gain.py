import pandas as pd
import pytest

from gain import gain_moyen


def souris(*lignes):
    cols = ["groupe", "poids_j0", "poids_j28"]
    return pd.DataFrame(lignes, columns=cols)


def test_gain_simple():
    df = souris(("T", 20.0, 25.0),
                ("T", 22.0, 26.0))
    assert gain_moyen(df)["T"] == pytest.approx(4.5)
