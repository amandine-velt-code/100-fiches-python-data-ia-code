library(MASS)                 # rlm()
d <- read.csv("souris.csv", row.names = "id")
x <- d$foie_g  # z robuste ; mad() inclut × 1,4826
rownames(d)[abs(x - median(x)) / mad(x) > 3.5]
d["S07", "foie_g"] <- 1310 / 1000  # erreur prouvée

# Régression : levier, résidu studentisé, Cook
m <- lm(foie_g ~ masse_g, data = d)
inf <- data.frame(levier = hatvalues(m),
                  resid = rstudent(m),
                  cook = cooks.distance(m))
round(inf[inf$cook > 4 / nrow(d), ], 2)

# Sensibilité : avec, sans S23, robuste (MM)
sans <- update(m, subset = rownames(d) != "S23")
mm <- rlm(foie_g ~ masse_g, data = d,
          method = "MM")
pente <- function(f) coef(f)[["masse_g"]]
round(c(avec = pente(m), sans = pente(sans),
        MM = pente(mm)), 3)
w <- setNames(mm$w, rownames(d))  # poids MM
round(w[c("S15", "S19", "S23")], 2)
