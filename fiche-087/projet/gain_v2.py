"""Gain de poids moyen par groupe, en grammes."""
import pandas as pd


def gain_moyen(df: pd.DataFrame) -> pd.Series:
    # -99 = non mesuré (voir CLAUDE.md)
    df = df.replace(-99, float("nan"))
    gain = df["poids_j28"] - df["poids_j0"]
    return gain.groupby(df["groupe"]).mean()
