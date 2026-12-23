df <- read.csv("essai.csv")          # 24 plantes

# Deux groupes indépendants, mesure continue
t <- t.test(hauteur_cm ~ traitement, data = df)
w <- wilcox.test(hauteur_cm ~ traitement, df)
cat(sprintf("t de Welch     p = %.4f\n", t$p.value))
cat(sprintf("Mann-Whitney   p = %.4f\n", w$p.value))

# Deux variables qualitatives : tableau 2 x 2
tab <- table(df$traitement, df$fleurie)
print(tab)
k <- chisq.test(tab)                 # chi-deux
print(k$expected)
f <- fisher.test(tab)
cat(sprintf("chi-deux       p = %.4f\n", k$p.value))
cat(sprintf("Fisher exact   p = %.4f\n", f$p.value))
