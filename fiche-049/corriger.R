df <- read.csv("pvaleurs.csv")      # 1 000 gènes
vrai <- df$vrai_effet                # simulé

cat("méthode     découvertes  vraies  fausses\n")
for (nom in c("none", "bonferroni", "holm", "BH")) {
  p_corr <- p.adjust(df$p, method = nom)
  rejet <- p_corr < 0.05
  cat(sprintf("%-11s %11d %7d %8d\n", nom,
              sum(rejet), sum(rejet & vrai),
              sum(rejet & !vrai)))
}
