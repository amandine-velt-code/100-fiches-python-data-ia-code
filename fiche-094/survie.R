library(survival)
d <- read.csv("cohorte.csv")
d$mois <- as.numeric(as.Date(d$fin) -
  as.Date(d$entree)) / 30.4375
km <- survfit(Surv(mois, evt) ~ traitement, d)
# courbes : plot(km) ; médianes : print(km)
m <- coxph(Surv(mois, evt) ~ traitement +
  age + avance, data = d)  # ex aequo : Efron
round(summary(m)$conf.int[, -2], 2)  # HR, IC
m$n  # analysés : lignes incomplètes retirées
cox.zph(m)  # risques proportionnels ?
