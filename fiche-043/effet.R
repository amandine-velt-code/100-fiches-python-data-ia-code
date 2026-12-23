df <- read.csv("essai.csv")          # fiche 42
a <- df$hauteur_cm[df$traitement == "azote"]
b <- df$hauteur_cm[df$traitement == "temoin"]

# 1. Effet brut : différence des moyennes, en cm
t <- t.test(a, b)                    # Welch
diff <- mean(a) - mean(b)
ic <- t$conf.int                     # IC de diff
cat(sprintf("différence %.1f cm,", diff),
    sprintf("IC à 95 %% [%.1f ; %.1f]\n",
            ic[1], ic[2]))
cat(sprintf("t = %.2f, ddl = %.1f, p = %.4f\n",
            t$statistic, t$parameter, t$p.value))

# 2. Effet standardisé : d de Cohen
na <- length(a); nb <- length(b)
# écart-type commun aux deux groupes
s <- sqrt(((na - 1) * var(a) + (nb - 1) * var(b)) /
          (na + nb - 2))
d <- diff / s
# g : d corrigé du biais des petits effectifs
g <- d * (1 - 3 / (4 * (na + nb) - 9))  # Hedges
cat(sprintf("d de Cohen = %.2f,", d),
    sprintf("g de Hedges = %.2f\n", g))
