library(shiny)
library(bslib)
d <- read.csv("echantillons.csv")   # 1 fois
d$recu <- as.Date(d$recu)
d$rendu <- as.Date(d$rendu)
d$delai <- as.numeric(d$rendu - d$recu)
mois <- function(x) format(x, "%Y-%m")
liste <- rev(unique(mois(sort(d$rendu)))[-1])
equipes <- sort(unique(d$equipe))
indic <- function(x, m) {         # comme fiche 36
  r <- x[mois(x$rendu) %in% m, ]
  c(recus = sum(mois(x$recu) == m),
    delai = median(r$delai),
    echecs = round(100 * mean(r$resultat ==
                              "échec"), 1))
}
precedent <- function(m)   # veille du 1er du mois
  mois(as.Date(paste0(m, "-01")) - 1)
ui <- page_sidebar(
  title = "Rendus à temps ?",
  sidebar = sidebar(
    selectInput("mois", "Mois", liste),
    checkboxGroupInput("eq", "Équipes", equipes,
                       selected = equipes)),
  layout_columns(
    value_box("Reçus", textOutput("recus")),
    value_box("Délai médian (j)",
              textOutput("delai")),
    value_box("Échecs (%)", textOutput("echecs"))))
server <- function(input, output, session) {
  filtre <- reactive({ req(input$eq)  # aucune ?
    d[d$equipe %in% input$eq, ] })
  ind <- reactive(list(
    i = indic(filtre(), input$mois),
    p = indic(filtre(), precedent(input$mois))))
  tuile <- function(k) renderText(   # "14 (+3)"
    sprintf("%g (%+g)", ind()$i[[k]],
            ind()$i[[k]] - ind()$p[[k]]))
  output$recus <- tuile("recus")
  output$delai <- tuile("delai")
  output$echecs <- tuile("echecs")
}
shinyApp(ui, server)
