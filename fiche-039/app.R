library(shiny)
library(bslib)
source("calculs.R")  # mois(), charger(), indic()…

# Lu une fois, au lancement (hors du serveur)
ech <- charger("echantillons.csv")
liste <- rev(unique(mois(sort(ech$rendu)))[-1])
equipes <- sort(unique(ech$equipe))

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
    ech[ech$equipe %in% input$eq, ] })

  ind <- reactive(list(  # i : ce mois ; p : avant
    i = indic(filtre(), input$mois),
    p = indic(filtre(), precedent(input$mois))))

  tuile <- function(cle) renderText(  # "14 (+3)"
    sprintf("%g (%+g)", ind()$i[[cle]],
            ind()$i[[cle]] - ind()$p[[cle]]))

  output$recus <- tuile("recus")
  output$delai <- tuile("delai")
  output$echecs <- tuile("echecs")
}

shinyApp(ui, server)
