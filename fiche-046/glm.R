library(MASS)                 # glm.nb

# 1. Logistique : germé (1) ou non (0)
g <- read.csv("graines.csv")
g$temp <- factor(g$temp)            # réf. : 15 °C
m1 <- glm(germe ~ dose + temp, data = g,
          family = binomial)        # lien logit
or <- exp(cbind(OR = coef(m1), confint(m1)))
print(round(or, 2))                 # OR, modèle 1

# 2. Poisson : comptages, durée d'observation
p <- read.csv("pucerons.csv")
m2 <- glm(pucerons ~ variete + offset(log(jours)),
          data = p, family = poisson)   # lien log
disp <- sum(residuals(m2, "pearson")^2) /
  df.residual(m2)
cat("dispersion :", round(disp, 1), "\n")  # > 1

# 3. Binomiale négative si surdispersion
m3 <- glm.nb(pucerons ~ variete +
               offset(log(jours)), data = p)
rt <- exp(cbind(RT = coef(m3), confint(m3)))
print(round(rt, 2))                 # RT, modèle 3
