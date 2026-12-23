# Classer des hauteurs de plantes (cm)
hauteurs = [42.5, 38.0, None, 81.2, 45.1]

# enumerate : numéro (à partir de 1) et valeur
for i, h in enumerate(hauteurs, start=1):
    if h is None:
        print(f"Plante {i} : manquante")
        continue  # plante suivante
    if h < 20 or h > 80:
        etat = "suspecte"
    elif h >= 45:
        etat = "haute"
    else:
        etat = "normale"
    print(f"Plante {i} : {h} cm, {etat}")

# while : répéter tant que la condition est vraie
semaine = 0
hauteur = 10.0
while hauteur < 40:
    hauteur *= 1.5  # +50 % par semaine
    semaine += 1
print(f"Semaine {semaine} : {hauteur:.1f} cm")
