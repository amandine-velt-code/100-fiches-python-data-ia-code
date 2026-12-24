library(MASS)  # rlm()
souris <- read.csv("souris.csv", row.names = "id")
souris["S07", "foie_g"] <- 1310 / 1000  # mg en g

# Régression : levier, résidu studentisé, Cook
mod <- lm(foie_g ~ masse_g, data = souris)
diag_reg <- data.frame(levier = hatvalues(mod),
                       resid = rstudent(mod),
                       cook = cooks.distance(mod))
seuil <- 4 / nrow(souris)  # 0,13
round(diag_reg[diag_reg$cook > seuil, ], 2)

# Sensibilité : avec, sans S23, robuste (MM)
garder <- rownames(souris) != "S23"
sans <- update(mod, subset = garder)
mm <- rlm(foie_g ~ masse_g, data = souris,
          method = "MM")
pente <- function(f) coef(f)[["masse_g"]]
round(c(avec = pente(mod), sans = pente(sans),
        MM = pente(mm)), 3)
poids <- setNames(mm$w, rownames(souris))
round(poids[c("S15", "S19", "S23")], 2)
