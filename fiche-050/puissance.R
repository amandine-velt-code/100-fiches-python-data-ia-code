# 1. Combien de plantes par groupe ?
# plus petit effet utile : 2 cm ; écart-type : 4 cm
r <- power.t.test(delta = 2, sd = 4, power = 0.80)
cat(sprintf("n par groupe : %.1f -> %d\n",
            r$n, ceiling(r$n)))
# puissance si on se limite à 12 par groupe
p <- power.t.test(n = 12, delta = 2, sd = 4)$power
cat(sprintf("puissance avec 12 par groupe : %.2f\n",
            p))

# 2. Vérifier par simulation : 2 000 essais fictifs
set.seed(34)                         # graine fixée
ok <- replicate(2000, {
  a <- rnorm(64, 20, 4)              # témoins
  b <- rnorm(64, 22, 4)              # + 2 cm
  # test de Student, comme ttest_ind
  t.test(a, b, var.equal = TRUE)$p.value < 0.05
})
cat(sprintf("puissance simulée (64) : %.2f\n",
            mean(ok)))

# 3. Plan en blocs, réduit pour l'affichage :
# 3 témoins et 3 azote tirés au sort par table
lot <- rep(c("temoin", "azote"), each = 3)
for (t in 1:4)
  cat("table", t, sample(lot), "\n")
