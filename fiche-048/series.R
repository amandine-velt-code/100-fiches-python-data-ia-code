d <- read.csv("conso.csv")
s <- ts(d$mwh, start = c(2017, 1), frequency = 12)
# 1. Décomposer : tendance + saison + reste
dec <- stl(s, s.window = 7)$time.series  # 7 ans
cat("saison janv., juil. :",
    round(dec[c(1, 7), "seasonal"], 1), "\n")
# 2. Autocorrélation : décalages de 1, 6, 12 mois
a <- acf(s, lag.max = 12, plot = FALSE)$acf
cat("ACF 1, 6, 12 :",      # a[1] : décalage 0
    round(a[c(2, 7, 13)], 2), "\n")
# 3. Prévoir 2024 en n'apprenant que 2017-2023
app <- window(s, end = c(2023, 12))  # 84 mois
test <- window(s, start = c(2024, 1))
m <- arima(app, order = c(1, 0, 0),
           seasonal = c(0, 1, 1), xreg = 1:84)
p <- predict(m, n.ahead = 12, newxreg = 85:96)
naif <- window(app, start = c(2023, 1))
mae <- function(x) round(mean(abs(test - x)), 1)
cat("MAE SARIMA :", mae(p$pred), "\n")
cat("MAE naïf saisonnier :",
    mae(as.numeric(naif)), "\n")
bas <- p$pred - 1.96 * p$se    # IP à 95 %
haut <- p$pred + 1.96 * p$se
cat("mois 2024 dans l'IP à 95 % :",
    sum(test >= bas & test <= haut), "\n")
print(round(coef(m), 2))     # ar1, sma1, pente
