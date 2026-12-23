def moyenne(valeurs):
    if not valeurs:  # liste vide : erreur explicite
        raise ValueError("moyenne d'une liste vide")
    return sum(valeurs) / len(valeurs)


def rapport(mesures):
    try:
        m = moyenne(mesures)
    except ValueError as e:
        return f"Pas de moyenne ({e})"
    return f"Moyenne : {m:.1f} cm"


print(rapport([42.5, 38.5]))
print(rapport([]))
