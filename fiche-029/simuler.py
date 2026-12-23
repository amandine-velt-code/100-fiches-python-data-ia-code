"""Données de la fiche 29 : un capteur de serre relève la température
toutes les heures, horodatée en UTC, du 1er mars au 30 avril 2027.
Panne du 10 avril 12 h au 12 avril 9 h (UTC) : lignes absentes.
Écrit serre.csv (instant ISO en UTC, temp en °C) et carnet.csv
(relevés manuels en heure de Paris, écrits à la française)."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(29)
t = pd.date_range("2027-03-01", "2027-04-30 23:00", freq="h",
                  tz="UTC")
jour = (t - t[0]).total_seconds() / 86400
heure_paris = t.tz_convert("Europe/Paris").hour
temp = (14 + 0.12 * jour
        + 5 * np.sin(2 * np.pi * (heure_paris - 9) / 24)
        + rng.normal(0, 0.8, len(t)))
d = pd.DataFrame({"instant": t.strftime("%Y-%m-%dT%H:%MZ"),
                  "temp": temp.round(1)})
panne = (t >= "2027-04-10 12:00Z") & (t < "2027-04-12 09:00Z")
d = d[~panne]
d.sample(frac=1, random_state=1).to_csv("serre.csv", index=False)
carnet = pd.DataFrame({
    "quand": ["27/03/2027 09:00", "28/03/2027 02:30",
              "28/03/2027 09:00", "31/10/2027 02:30"],
    "arrosage_l": [12, 3, 11, 4]})
carnet.to_csv("carnet.csv", index=False)
print(len(d), "relevés,", panne.sum(), "heures de panne")
