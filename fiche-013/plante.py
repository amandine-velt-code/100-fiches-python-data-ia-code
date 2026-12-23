class Plante:
    """Une plante suivie dans un essai."""

    def __init__(self, code, espece, hauteur=0.0):
        # attributs : propres à chaque objet
        self.code = code
        self.espece = espece
        self.hauteur = hauteur

    def pousser(self, cm):
        """Méthode : modifie l'objet lui-même."""
        self.hauteur += cm

    def __repr__(self):
        """Ce que print() affiche."""
        return f"{self.code} : {self.hauteur} cm"


p1 = Plante("P01", "blé", 42.5)   # deux objets
p2 = Plante("P02", "orge")        # hauteur : 0.0
p1.pousser(3.0)
print(p1.hauteur, p2.hauteur)
print(p1)                          # __repr__
print(type(p1).__name__, isinstance(p2, Plante))
