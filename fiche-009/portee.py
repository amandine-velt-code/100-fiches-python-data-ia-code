seuil = 45            # variable globale


def classer(h):
    seuil = 20        # locale : la globale reste 45
    return h >= seuil


print(classer(30), seuil)


# Piège : une liste par défaut est partagée
def ajouter(x, liste=[]):
    liste.append(x)
    return liste


print(ajouter(1))  # [1]
print(ajouter(2))  # [1, 2] : la liste a gardé 1 !


# Correction : None par défaut
def ajouter_ok(x, liste=None):
    if liste is None:  # is : « est exactement »
        liste = []
    liste.append(x)
    return liste


print(ajouter_ok(1))  # [1]
print(ajouter_ok(2))  # [2]
