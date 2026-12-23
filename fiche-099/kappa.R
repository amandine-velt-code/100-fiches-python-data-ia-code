# Le même kappa en R, par sa formule
d <- read.csv("codes.csv")  # écrit par verifier.py
kappa <- function(a, b) {
  niv <- union(a, b)
  t <- prop.table(table(factor(a, niv),
                        factor(b, niv)))
  po <- sum(diag(t))  # accord observé
  pe <- sum(rowSums(t) * colSums(t))  # hasard
  c(accord = po, kappa = (po - pe) / (1 - pe))
}
round(rbind("humain/p1" = kappa(d$humain, d$p1),
            "p1/p2" = kappa(d$p1, d$p2)), 3)
