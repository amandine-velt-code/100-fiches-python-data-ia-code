library(lmerTest)  # charge lme4 ; ddl
library(emmeans)  # ddl de Kenward-Roger si pbkrtest
d <- read.csv("essai_champ_net.csv")
# aléatoires : site, bloc, variété x site
m <- lmer(rendement ~ variete + (1 | site) +
  (1 | site:bloc) + (1 | site:variete), d)
r <- as.data.frame(ranova(m))  # LRT par terme
round(r[4, 4:6], 3)  # ligne de variété x site
(em <- emmeans(m, "variete"))  # moyennes ajustées
ct <- contrast(em, "trt.vs.ctrl")  # contre Ref
s <- summary(ct, infer = TRUE)  # Dunnett approché
# écart, ddl, IC à 95 % et p ajustés
print(s[, c(1, 2, 4, 5, 6, 8)], digits = 3)
