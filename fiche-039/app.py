from shiny import reactive, req
from shiny.express import input, render, ui

from calculs import indicateurs, precedent
from globals import ech, equipes, liste

ui.page_opts(title="Rendus à temps ?")
with ui.sidebar():
    ui.input_select("mois", "Mois", liste)
    ui.input_checkbox_group(
        "eq", "Équipes", equipes, selected=equipes)

@reactive.calc            # recalculé seulement
def filtre():             # si les équipes changent
    eq = req(input.eq())  # aucune : on attend
    return ech[ech["equipe"].isin(eq)]

@reactive.calc
def ind():
    mois = input.mois()
    return (indicateurs(filtre(), mois),
            indicateurs(filtre(), precedent(mois)))

def tuile(cle):           # "14 (+3)"
    i, p = ind()          # i : ce mois ; p : avant
    return f"{i[cle]:g} ({i[cle] - p[cle]:+g})"

with ui.layout_columns():
    with ui.value_box():
        "Reçus"
        @render.text
        def recus():
            return tuile("reçus")
    with ui.value_box():
        "Délai médian (j)"
        @render.text
        def delai():
            return tuile("délai médian (j)")
    with ui.value_box():
        "Échecs (%)"
        @render.text
        def echecs():
            return tuile("échecs (%)")
