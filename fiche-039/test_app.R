library(shiny)
testServer(shinyAppDir("."), {   # sans navigateur
  toutes <- c("Génomique", "Microbio", "Neuro",
              "Plantes")
  session$setInputs(mois = "2026-11", eq = toutes)
  stopifnot(output$delai == "14 (+3)")
  session$setInputs(eq = "Plantes")   # filtre
  cat(output$delai, "\n")   # 15 (+5)
})
