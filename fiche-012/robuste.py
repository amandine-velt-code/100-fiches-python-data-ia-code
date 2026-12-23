def lire_hauteur(texte):
    """Convertit '42,5' en 42.5, refuse le reste."""
    # texte invalide : float() lève ValueError
    h = float(texte.replace(",", "."))
    if h < 0:
        raise ValueError(f"hauteur négative : {h}")
    return h


saisies = ["42,5", "38", "abc", "-3"]
valides = []
for s in saisies:
    try:
        h = lire_hauteur(s)
    except ValueError as e:  # e : l'erreur
        print(f"{s!r} : {e}")
    else:                    # si aucune erreur
        valides.append(h)
print(valides)

# KeyError : une clé absente du dictionnaire
especes = {"P01": "blé"}
cle = "P09"
try:
    print(especes[cle])
except KeyError:
    print(f"Code inconnu : {cle}")
finally:                 # dans tous les cas
    print("Fin du contrôle")
