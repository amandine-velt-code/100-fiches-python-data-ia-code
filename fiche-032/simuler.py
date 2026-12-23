"""Données de la fiche 32 : un réseau de 250 capteurs de température
répartis dans 5 régions relève la température et l'humidité toutes
les heures pendant l'année 2026 (2 190 000 lignes, rangées dans
l'ordre du temps). 0,5 % des températures manquent (capteur muet).
Écrit mesures.csv dans le dossier courant (environ 90 Mo)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(32)
REGIONS = ["Alsace", "Bretagne", "Corse", "Normandie", "Occitanie"]
DECALAGE = np.array([-1.0, 0.5, 4.0, -0.5, 2.5])  # °C selon la région
n_cap = 250
capteurs = np.array([f"C{i:03d}" for i in range(1, n_cap + 1)])
reg_cap = rng.integers(0, len(REGIONS), n_cap)
instants = pd.date_range("2026-01-01", "2026-12-31 23:00", freq="h")
nh = len(instants)
# une ligne par (heure, capteur), dans l'ordre du temps
h = np.repeat(np.arange(nh), n_cap)
c = np.tile(np.arange(n_cap), nh)
jour = h / 24
heure = h % 24
temp = (12 - 8 * np.cos(2 * np.pi * (jour - 15) / 365)
        + DECALAGE[reg_cap[c]]
        + 4 * np.sin(2 * np.pi * (heure - 9) / 24)
        + rng.normal(0, 1.5, len(h)))
temp = temp.round(1)
temp[rng.random(len(h)) < 0.005] = np.nan
hum = np.clip(np.round(75 - 1.5 * (temp - 12)
                       + rng.normal(0, 8, len(h))), 20, 100)
hum = np.where(np.isnan(hum), 75, hum).astype(np.int64)
d = pd.DataFrame({
    "instant": instants[h],
    "capteur": capteurs[c],
    "region": np.array(REGIONS)[reg_cap[c]],
    "temp": temp,
    "humidite": hum,
})
d.to_csv("mesures.csv", index=False, date_format="%Y-%m-%d %H:%M")
print(len(d), "lignes,", int(np.isnan(temp).sum()), "températures manquantes")
