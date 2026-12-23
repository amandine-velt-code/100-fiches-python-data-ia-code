# Les cinq types de base
import math

age = 34  # int : nombre entier
taille = 1.68  # float : nombre à virgule
espece = "blé"  # str : texte
irrigue = True  # bool : vrai ou faux
note = None  # None : pas de valeur
print(type(age), type(espece))

# Division, division entière, reste, puissance
print(7 / 2, 7 // 2, 7 % 2, 2 ** 3)

# Conversions : texte -> nombre, nombre -> texte
print(int("42") + 1, float("3.5"), str(12) + " cm")

# Les float ne sont pas exacts en binaire
print(0.1 + 0.2)
print(math.isclose(0.1 + 0.2, 0.3))
