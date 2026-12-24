df <- read.csv("souris.csv",
               na.strings = c("NA", "-99"))
df$gain <- df$poids_j28 - df$poids_j0

# 1. Combien de souris ont vraiment servi ?
n <- sum(!is.na(df$gain))

# 2. L'écart des moyennes annoncé (1,4 g) ?
m <- tapply(df$gain, df$groupe, mean, na.rm = TRUE)
ecart <- m[["traite"]] - m[["temoin"]]

# 3. Le test de l'IA, par souris : Student
# (var.equal = TRUE ; sinon t.test fait un Welch)
p_ia <- t.test(gain ~ groupe, data = df,
               var.equal = TRUE)$p.value

# 4. Le plan : moyenne par cage (NA ignorés),
# puis régression avec le sexe
cages <- aggregate(gain ~ cage + groupe + sexe,
                   data = df, FUN = mean)
fit <- lm(gain ~ groupe + sexe, data = cages)
coefs <- summary(fit)$coefficients
p_plan <- coefs["groupetraite", "Pr(>|t|)"]
ic <- confint(fit)["groupetraite", ]

# 5. Le Shapiro-Wilk annoncé (p = 0,41) ?
res <- residuals(lm(gain ~ groupe, data = df))
p_sw <- shapiro.test(res)$p.value

cat(sprintf("souris utilisées : %d\n", n))
cat(sprintf("écart traité-témoin : %.2f g\n",
            ecart))
cat(sprintf("p par souris (IA) : %.3f\n", p_ia))
cat(sprintf("p par cage (plan) : %.3f\n", p_plan))
cat(sprintf("IC 95 %% : [%.2f ; %.2f] g\n",
            ic[1], ic[2]))
cat(sprintf("Shapiro (résidus) : %.2f\n", p_sw))
