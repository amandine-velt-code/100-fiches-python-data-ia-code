from convertir import en_cm


def test_mm_en_cm():
    # Préparer : une valeur au résultat connu
    hauteur_mm = 450
    # Agir : appeler la fonction testée
    resultat = en_cm(hauteur_mm, "mm")
    # Vérifier : comparer au résultat attendu
    assert resultat == 45
