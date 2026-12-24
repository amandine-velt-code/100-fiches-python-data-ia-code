# Fiche 39 (dépôt du code du livre) : calculs
# du tableau de bord en R, mêmes définitions
# que calculs.py (fiche 38) et la fiche 36.
mois <- function(x) format(x, "%Y-%m")

charger <- function(chemin) {
  ech <- read.csv(chemin)
  ech$recu <- as.Date(ech$recu)
  ech$rendu <- as.Date(ech$rendu)
  ech$delai <- as.numeric(ech$rendu - ech$recu)
  ech
}

# reçus du mois ; délai, échecs : rendus
indic <- function(x, m) {
  r <- x[mois(x$rendu) %in% m, ]
  c(recus = sum(mois(x$recu) == m),
    delai = median(r$delai),
    echecs = round(100 * mean(r$resultat ==
                              "échec"), 1))
}

precedent <- function(m)   # veille du 1er du mois
  mois(as.Date(paste0(m, "-01")) - 1)
