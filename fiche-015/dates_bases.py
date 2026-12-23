import datetime as dt

# 1. Créer une date, puis une date et heure
d = dt.date(2026, 12, 22)
t = dt.datetime(2026, 12, 22, 9, 15)
print(d, "|", t)

# 2. Lire un texte : ISO 8601, ou format local
iso = dt.datetime.fromisoformat("2026-12-22T09:15")
fr = dt.datetime.strptime("22/12/2026 09:15",
                          "%d/%m/%Y %H:%M")
print(iso == fr)

# 3. Écrire : ISO (fichiers), français (lecteurs)
print(t.isoformat())
print(t.strftime("%d/%m/%Y à %H h %M"))

# 4. Durées : une soustraction donne un timedelta
semis = dt.date(2026, 9, 15)
ecart = d - semis
print(ecart.days, "jours depuis le semis")
print(ecart.total_seconds() / 3600, "heures")
print(d + dt.timedelta(weeks=2))
print(dt.timedelta(hours=36).total_seconds())

# 5. Jour (lundi = 0, mardi = 1), semaine ISO
print(d.weekday(), d.isocalendar().week)
