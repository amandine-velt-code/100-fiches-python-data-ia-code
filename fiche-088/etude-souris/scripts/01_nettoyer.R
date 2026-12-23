# Données brutes -> données propres (lecture seule
# pour les brutes : on ne les modifie jamais)
df <- read.csv("donnees/brutes/souris.csv",
               na.strings = c("NA", "-99"))
df$gain <- df$poids_j28 - df$poids_j0
write.csv(df, "resultats/propres.csv",
          row.names = FALSE)
