# Ajoute une ligne à journal.csv (créé au besoin)
journaliser <- function(outil, objectif, decision,
    verification,
    donnees = "donnees/brutes/souris.csv") {
  git <- function(...) system2("git", c(...),
                               stdout = TRUE)
  # Identifiant court du dernier commit Git
  commit <- git("rev-parse", "--short", "HEAD")
  if (!length(commit)) stop("pas de dépôt Git")
  # Modifié depuis le commit ? on prévient
  if (length(git("status", "--porcelain", "-uno",
                 "--", ".", ":!journal.csv")))
    warning("fichiers non commités")
  # Empreinte SHA-256 : change si un octet change
  sha <- unname(tools::sha256sum(donnees))
  ligne <- data.frame(
    date = format(Sys.Date()),  # AAAA-MM-JJ
    outil, objectif, decision, verification,
    commit, empreinte = substr(sha, 1, 12))
  neuf <- !file.exists("journal.csv")
  # Guillemets doublés "", comme csv en Python
  write.table(ligne, "journal.csv", sep = ",",
              append = !neuf, col.names = neuf,
              row.names = FALSE, qmethod = "double")
}
# Exemple, en fin de session, après le commit :
journaliser("Claude Opus 5.6 (claude.ai)",
            "coder le test du plan",
            "lm par cage, refus du t par souris",
            "p recalculé en R et en Python")
