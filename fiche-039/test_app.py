from shiny.playwright import controller
from shiny.pytest import create_app_fixture

app = create_app_fixture("app.py")

def test_filtre(page, app):  # fixtures pytest
    page.goto(app.url)  # mois par défaut
    delai = controller.OutputText(page, "delai")
    delai.expect_value("14 (+3)")
    eq = controller.InputCheckboxGroup(page, "eq")
    eq.set(["Plantes"])               # filtre
    delai.expect_value("15 (+5)")
