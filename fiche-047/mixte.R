library(lmerTest)  # charge lme4 ; p-valeurs

d <- read.csv("croissance.csv")   # format long
d$sem_c <- d$semaine - 2.5        # 0 : mi-essai
# Hauteur et vitesse propres à chaque plant
m <- lmer(hauteur ~ sem_c * engrais +
            (1 + sem_c | plante), data = d)
print(VarCorr(m), comp = "Variance")
s <- coef(summary(m))       # df : Satterthwaite
p <- format.pval(s[, 5], digits = 2, eps = 0.001)
print(noquote(cbind(round(s[, 1:3], 2), p)),
      right = TRUE)
ic <- confint(m, parm = "beta_", quiet = TRUE)
print(round(ic, 2))     # IC à 95 % (profil)
