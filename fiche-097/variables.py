import pandas as pd
S = ["vib", "temp", "pres"]  # capteurs
c = pd.read_csv("capteurs.csv.gz", parse_dates=[1])
j = (c.set_index("instant").groupby("machine")[S]
     .resample("D").mean().reset_index()  # par jour
     .rename(columns={"instant": "jour"}))
# cible : panne suivante (date) dans 1 à 7 jours
p = pd.read_csv("pannes.csv", parse_dates=["date"])
d = pd.merge_asof(j.sort_values("jour"),
                  p.sort_values("date"),
                  left_on="jour", right_on="date",
                  by="machine", direction="forward")
d["y"] = (d.date - d.jour).dt.days.between(1, 7)
# fenêtres passées, remises à zéro par panne
cyc = d.groupby(["machine", "date"], dropna=False)
def moy(n):     # n jours, au moins n // 3 mesurés
    return cyc[S].transform(
        lambda s: s.rolling(n, n // 3).mean())
niv = moy(7)                    # niveau sur 7 jours
ec = (niv - moy(30)).add_suffix("_e")  # écart
v = d[["machine", "jour", "date", "y"]]
v = v.join(niv).join(ec)[d.jour != d.date]
v.to_parquet("jours.parquet")   # sans jour de panne
