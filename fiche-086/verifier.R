# verifier.R : refaire en R ce qui se vérifie
v <- read.csv("donnees.csv")
for (jeu in c("net", "limite")) {
  x <- split(v$valeur[v$jeu == jeu],
             v$groupe[v$jeu == jeu])
  a <- x[["témoin"]]; b <- x[["traité"]]
  mw <- wilcox.test(a, b, exact = TRUE)
  lg <- t.test(log(a), log(b), var.equal = TRUE)
  f <- paste("%s : U = %.0f, p MW = %.4f,",
             "p t/log = %.4f\n")
  cat(sprintf(f, jeu, mw$statistic, mw$p.value,
              lg$p.value))
}
