suppressMessages(library(mice))
df <- read.csv("releves_azote.csv",
               na.strings = c("", "nd", "-999"))
X <- df[, c("azote", "hauteur")]
md.pattern(X, plot = FALSE)   # motifs de manques

# 35 jeux complétés (35 % de lignes incomplètes)
imp <- mice(X, m = 35, seed = 1,
            printFlag = FALSE)
# sur chaque jeu, lm(y ~ 1) estime la moyenne
fit <- with(imp, lm(hauteur ~ 1))
# combinaison des 35 résultats (Rubin)
r <- summary(pool(fit), conf.int = TRUE)
cat(sprintf("mice  %.1f  IC 95 %% [%.1f ; %.1f]\n",
            r$estimate, r$conf.low, r$conf.high))
# à comparer : cas complets seulement
t <- t.test(X$hauteur)
ic <- t$conf.int
cat(sprintf("cc    %.1f  IC 95 %% [%.1f ; %.1f]\n",
            t$estimate, ic[1], ic[2]))
