def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)


def rapport(mesures):
    m = moyenne(mesures)
    return f"Moyenne : {m:.1f} cm"


print(rapport([42.5, 38.5]))
print(rapport([]))  # liste vide : len = 0
