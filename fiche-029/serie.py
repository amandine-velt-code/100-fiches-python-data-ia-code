import pandas as pd

# 1. Convertir le texte en dates (ici en UTC)
df = pd.read_csv("serre.csv")
df["instant"] = pd.to_datetime(df["instant"],
                               utc=True)
print(df["instant"].dtype)

# 2. En faire un index trié, à l'heure de Paris
s = (df.set_index("instant")["temp"]
       .sort_index()
       .tz_convert("Europe/Paris"))
print(s.loc["2027-03-28 00:00":"2027-03-28 03:00"])

# 3. Rééchantillonner : un résumé par jour
j = s.resample("D").agg(["mean", "count"])
print(j.loc["2027-04-10":"2027-04-12"].round(1))

# 4. Fenêtre glissante de 7 jours (en temps)
m7 = s.rolling("7D", min_periods=24 * 5).mean()
print(m7.loc["2027-04-30 23:00"].round(1))

# 5. Moyenne par heure (0-23), puis l'heure
#    du minimum et celle du maximum
h = s.groupby(s.index.hour).mean()
print(h.idxmin(), "h :", round(h.min(), 1),
      "|", h.idxmax(), "h :", round(h.max(), 1))
