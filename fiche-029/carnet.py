import pandas as pd

c = pd.read_csv("carnet.csv")
# format explicite : jour/mois, pas mois/jour
q = pd.to_datetime(c["quand"],
                   format="%d/%m/%Y %H:%M")
# heure locale sans fuseau -> heure de Paris
try:
    q.dt.tz_localize("Europe/Paris")
except ValueError as e:
    print(str(e)[:41])  # 41 premiers caractères
# 02:30 n'existe pas le 28/03 (on saute à 3 h),
# existe deux fois le 31/10 : NaT à vérifier
loc = q.dt.tz_localize("Europe/Paris",
                       nonexistent="NaT",
                       ambiguous="NaT")
c["utc"] = loc.dt.tz_convert("UTC")
print(c[["quand", "utc"]].to_string(index=False))
