# Brouillon de déclaration, tiré du journal
j <- read.csv("journal.csv", fileEncoding = "UTF-8")
# Arrêt clair si le journal est vide ou mal daté
stopifnot(nrow(j) > 0, !is.na(as.Date(j$date)))
jma <- function(d) format(as.Date(d), "%d/%m/%Y")
# Période d'usage : un jour, ou du … au …
periode <- function(d) {
  a <- jma(min(d)); b <- jma(max(d))
  if (a == b) paste("le", a)
  else paste("du", a, "au", b)
}
# Une phrase par outil : période, puis usages
phrase <- function(o) {
  d <- j[j$outil == o, ]  # lignes de cet outil
  usages <- paste(unique(d$objectif),
                  collapse = ", ")
  paste0(o, ", ", periode(d$date),
         ", pour : ", usages)
}
outils <- unique(j$outil)
verifs <- unique(j$verification)
texte <- paste0(
  "Nous avons utilisé ",
  paste(sapply(outils, phrase), collapse = " ; "),
  ". Vérifications : ",
  paste(verifs, collapse = ", "),
  ". Les auteurs ont relu et validé le code et",
  " le texte, et en assument la responsabilité.")
# Lignes de moins de 53 caractères, dans un fichier
writeLines(strwrap(texte, 53), "declaration.txt")
