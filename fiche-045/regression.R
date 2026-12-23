df <- read.csv("sol.csv")            # 30 plantes
x <- df$azote_mg_kg; y <- df$biomasse_g

# 1. Corrélation : force du lien
r <- cor.test(x, y)                  # Pearson
# ex æquo : p approchée (exact = FALSE)
rho <- cor.test(x, y, method = "spearman",
                exact = FALSE)
cat(sprintf("Pearson r = %.2f, p = %.1e\n",
            r$estimate, r$p.value))
cat(sprintf("Spearman rho = %.2f\n", rho$estimate))

# 2. Régression : y = a + b * x + erreur
m <- lm(biomasse_g ~ azote_mg_kg, data = df)
ab <- coef(m)                        # a, b
ic <- confint(m)["azote_mg_kg", ]
cat(sprintf("ordonnée a = %.2f g,", ab[1]),
    sprintf("pente b = %.4f g par mg/kg\n", ab[2]))
cat(sprintf("IC à 95 %% de b [%.4f ; %.4f],",
            ic[1], ic[2]),
    sprintf("R² = %.2f\n", summary(m)$r.squared))
