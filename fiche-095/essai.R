library(lmerTest)  # charge lme4 ; ddl
library(emmeans)  # ddl de Kenward-Roger si pbkrtest
essai <- read.csv("essai_champ_net.csv")

# 3. Aléatoires : site, bloc, variété x site
modele <- lmer(rendement ~ variete + (1 | site) +
  (1 | site:bloc) + (1 | site:variete), essai)

# 4. LRT de chaque terme aléatoire
lrt <- as.data.frame(ranova(modele))
round(lrt[4, 4:6], 3)  # ligne de variété x site

# 5. Moyennes ajustées, puis contrastes à Ref
(moyennes <- emmeans(modele, "variete"))
contrastes <- contrast(moyennes, "trt.vs.ctrl")
dunnett <- summary(contrastes, infer = TRUE)
# écart, ddl, IC à 95 % et p ajustés (Dunnett)
print(dunnett[, c(1, 2, 4, 5, 6, 8)], digits = 3)
