# 1. Paradoxe de Simpson
df <- read.csv("parcelles_sols.csv")
brut <- lm(rendement ~ dose, data = df)
ajuste <- lm(rendement ~ dose + sol, data = df)
cat(sprintf("pente sans le sol : %.2f\n",
            coef(brut)["dose"]))
cat(sprintf("pente à sol égal  : %.2f\n",
            coef(ajuste)["dose"]))

# 2. p-hacking : 10 000 essais SANS aucun effet,
# 5 variables mesurées, on garde la meilleure
set.seed(35)
p <- replicate(10000, sapply(1:5, function(j)
  t.test(rnorm(20), rnorm(20),   # comme ttest_ind
         var.equal = TRUE)$p.value))
# p : 5 lignes (variables) x 10 000 colonnes
cat(sprintf("faux positifs, 1 variable : %.3f\n",
            mean(p[1, ] < 0.05)))
cat(sprintf("faux positifs, meilleure / 5 : %.3f\n",
            mean(apply(p, 2, min) < 0.05)))
