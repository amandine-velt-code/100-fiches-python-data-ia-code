import pandas as pd

CAPTEURS = ["vib", "temp", "pres"]
releves = pd.read_csv("capteurs.csv.gz",
                      parse_dates=[1])

# 1. Moyenne par jour et par machine
par_jour = (releves.set_index("instant")
            .groupby("machine")[CAPTEURS]
            .resample("D").mean().reset_index()
            .rename(columns={"instant": "jour"}))

# 2. Cible : panne suivante (date) dans 1 à 7 jours
pannes = pd.read_csv("pannes.csv",
                     parse_dates=["date"])
jours = pd.merge_asof(
    par_jour.sort_values("jour"),
    pannes.sort_values("date"),
    left_on="jour", right_on="date",
    by="machine", direction="forward")
delai = (jours.date - jours.jour).dt.days
jours["y"] = delai.between(1, 7)

# 3. Fenêtres passées, remises à zéro par panne
cycles = jours.groupby(["machine", "date"],
                       dropna=False)

def moyenne(n):  # n jours, au moins n // 3 mesurés
    return cycles[CAPTEURS].transform(
        lambda s: s.rolling(n, n // 3).mean())

niveau = moyenne(7)  # niveau sur 7 jours
ecart = (niveau - moyenne(30)).add_suffix("_e")
table = jours[["machine", "jour", "date", "y"]]
table = table.join(niveau).join(ecart)
# sans les jours de panne eux-mêmes
table = table[jours.jour != jours.date]
table.to_parquet("jours.parquet")
