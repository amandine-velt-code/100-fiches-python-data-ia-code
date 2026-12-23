# Poids de souris en g (une ligne = une souris)
df <- read.csv2("mesures.csv")

# Contrôles de bon sens : si une condition est
# fausse, le script s'arrête avec une erreur.
stopifnot(
  # 120 souris, comme prévu dans le protocole
  nrow(df) == 120,
  # pas deux fois la même souris
  !anyDuplicated(df$id),
  # poids plausibles : entre 0 et 60 g
  # (na.rm = TRUE : on ignore les manquants)
  all(df$poids > 0 & df$poids < 60, na.rm = TRUE)
)

# Moyenne des 5 premiers poids :
# refaites-la à la main pour comparer
mean(df$poids[1:5])
