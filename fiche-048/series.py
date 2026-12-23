import numpy as np
import pandas as pd
from statsmodels.tsa.seasonal import STL
from statsmodels.tsa.stattools import acf
from statsmodels.tsa.statespace.sarimax import (
    SARIMAX)

s = pd.read_csv("conso.csv", index_col="mois",
                parse_dates=True)["mwh"]
s = s.asfreq("MS")   # MS : 1er du mois ; trou = NaN
# 1. Décomposer : tendance + saison + reste
d = STL(s, period=12, seasonal=7,  # saison : 7 ans
        seasonal_deg=0).fit()   # degré de stl() R
print("saison janv., juil. :",
      d.seasonal.iloc[[0, 6]].round(1).tolist())
# 2. Autocorrélation : décalages de 1, 6, 12 mois
a = acf(s, nlags=12)    # a[0] = 1 (décalage 0)
print("ACF 1, 6, 12 :",
      a[[1, 6, 12]].round(2).tolist())
# 3. Prévoir 2024 en n'apprenant que 2017-2023
app, test = s[:"2023"], s["2024":]
t = np.arange(1, len(s) + 1)  # temps ; 84 = 7 × 12
m = SARIMAX(app, exog=t[:84], order=(1, 0, 0),
            seasonal_order=(0, 1, 1, 12))
m = m.fit(disp=False)
prev = m.get_forecast(12, exog=t[84:])
ic = prev.conf_int()              # IP à 95 %
dedans = test.between(ic.iloc[:, 0], ic.iloc[:, 1])
naif = app.iloc[-12:].to_numpy()  # 2023
mae = lambda p: round(np.mean(np.abs(test - p)), 1)
print("MAE SARIMA :", mae(prev.predicted_mean))
print("MAE naïf saisonnier :", mae(naif))
print("mois 2024 dans l'IP à 95 % :", dedans.sum())
