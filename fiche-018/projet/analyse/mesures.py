"""Calculs sur les hauteurs de plantes."""

SEUIL_CM = 45.0          # constante du module


def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)


def en_cm(valeur, unite):
    facteurs = {"mm": 0.1, "cm": 1, "m": 100}
    return valeur * facteurs[unite]


# Pour la démonstration seulement (voir section 1)
print("module chargé, __name__ =", __name__)

if __name__ == "__main__":
    # Seulement si on lance CE fichier directement
    print("Test rapide :", moyenne([40.0, 50.0]))
