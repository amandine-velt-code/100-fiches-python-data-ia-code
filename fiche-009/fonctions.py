def moyenne(valeurs, decimales=1):
    """Renvoie la moyenne arrondie d'une liste."""
    total = sum(valeurs)       # variable locale
    return round(total / len(valeurs), decimales)


hauteurs = [42.5, 38.0, 81.2, 45.1]
print(moyenne(hauteurs))               # défaut : 1
print(moyenne(hauteurs, decimales=0))  # par nom


def bornes(valeurs):
    """Renvoie deux valeurs : un tuple."""
    return min(valeurs), max(valeurs)


bas, haut = bornes(hauteurs)
print(bas, haut)


# Passer une fonction à sorted : tri par hauteur
plantes = [("P01", 42.5), ("P02", 38.0),
           ("P03", 81.2)]
print(sorted(plantes, key=lambda p: p[1]))
