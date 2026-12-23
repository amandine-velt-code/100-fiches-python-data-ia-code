import datetime as dt
from zoneinfo import ZoneInfo

paris = ZoneInfo("Europe/Paris")
# Date, heure et fuseau : une date avisée
rdv = dt.datetime(2026, 12, 22, 9, 15,
                  tzinfo=paris)
print(rdv.isoformat())

# Le même instant, vu d'ailleurs
print(rdv.astimezone(ZoneInfo("Asia/Tokyo")))
print(rdv.astimezone(dt.UTC))

# Maintenant, en UTC (utcnow est obsolète)
maintenant = dt.datetime.now(dt.UTC)
print(maintenant.tzinfo)

# Du 24/10/2026 midi au 25 midi : 24 h
# d'horloge, mais 25 h réelles (heure d'hiver)
a = dt.datetime(2026, 10, 24, 12, tzinfo=paris)
b = a + dt.timedelta(hours=24)
print(b)
print(b - a)  # même fuseau : calcul d'horloge
print(b.astimezone(dt.UTC) - a.astimezone(dt.UTC))

# 28/03/2027 : 2 h 30 n'existe pas à Paris
x = dt.datetime(2027, 3, 28, 2, 30, tzinfo=paris)
print(x.astimezone(dt.UTC).astimezone(paris))
