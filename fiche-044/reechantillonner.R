library(boot)                         # boot 1.3
df <- read.csv("essai.csv")           # fiche 42

ecart <- function(d, i) {      # i : lignes tirées
  y <- d$hauteur_cm[i]
  g <- d$traitement[i]
  mean(y[g == "azote"]) - mean(y[g == "temoin"])
}

# 1. Bootstrap stratifié : tirage par groupe
set.seed(44)                          # graine
bt <- boot(df, ecart, R = 9999,
           strata = factor(df$traitement))
ic <- boot.ci(bt, type = c("perc", "bca"))
# bornes de l'IC : colonnes 4 et 5
cat(sprintf("%-11s [%.2f ; %.2f]\n",
            c("percentile", "BCa"),
            c(ic$percent[4], ic$bca[4]),
            c(ic$percent[5], ic$bca[5])), sep = "")

# 2. Permutation : sample() mélange sans remise
nul <- replicate(9999, {
  d <- df
  d$traitement <- sample(d$traitement)
  ecart(d, seq_len(nrow(d)))
})
# b : bt$t0 = écart observé, 1e-9 = arrondi
b <- sum(abs(nul) >= abs(bt$t0) - 1e-9)
p <- (b + 1) / (9999 + 1)       # + 1 : l'observé
cat(sprintf("permutation p = %.4f\n", p))

# 3. Pour comparer : IC du test t de Welch
w <- t.test(hauteur_cm ~ traitement, data = df)
cat(sprintf("Welch       [%.2f ; %.2f]\n",
            w$conf.int[1], w$conf.int[2]))
