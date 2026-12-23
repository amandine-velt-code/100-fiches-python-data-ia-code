"""Données fictives de la fiche 61 (non imprimé).

vigne_2025.csv : 2000 plants de vigne de la saison 2025 (humidité en %,
température en °C, cépage) et s'ils sont tombés malades (0/1).
lots_2026.csv : trois lots de 500 plants de la même période de 2026,
reçus après la mise en service, avec leurs vraies étiquettes :
- stable  : même population, même règle ;
- capteur : nouveau capteur d'humidité, qui lit 8 points de trop ; la
  maladie dépend toujours de l'humidité vraie (dérive des données) ;
- souche  : mêmes mesures, mais une nouvelle souche du champignon touche
  la syrah plutôt que le pinot (dérive du concept).
"""
import numpy as np
import pandas as pd

rng = np.random.default_rng(1)
CEPAGES = ["merlot", "syrah", "pinot"]


def plants(n, sensible="pinot", decalage=0.0):
    hum = rng.normal(70, 10, n).clip(20, 100)
    temp = rng.normal(22, 3, n)
    cep = rng.choice(CEPAGES, n)
    logit = (-1.0 + 0.12 * (hum - 70) + 0.3 * (temp - 22)
             + 1.5 * (cep == sensible))
    malade = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    return pd.DataFrame({
        "humidite": (hum + decalage).clip(0, 100).round(1),
        "temp": temp.round(1), "cepage": cep, "malade": malade})


plants(2000).to_csv("vigne_2025.csv", index=False)
lots = pd.concat([
    plants(500).assign(lot="stable"),
    plants(500, decalage=8.0).assign(lot="capteur"),
    plants(500, sensible="syrah").assign(lot="souche")])
lots.to_csv("lots_2026.csv", index=False)
