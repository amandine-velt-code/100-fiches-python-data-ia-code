def en_cm(valeur, unite):
    facteurs = {"mm": 10, "cm": 1, "m": 100}
    return valeur * facteurs[unite]
