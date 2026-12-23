# Listes : une suite ordonnée, modifiable
especes = ["blé", "orge", "maïs"]
especes.append("colza")  # ajouter à la fin
print(especes[0], especes[-1], especes[1:3])
print(len(especes), "orge" in especes)

# Dictionnaires : des paires clé -> valeur
plante = {"code": "P01", "hauteur": 42.5}
plante["hauteur"] = 43.0  # modifier
plante["espece"] = "blé"  # ajouter une clé
print(plante.get("couleur", "inconnue"))
# items() : les paires (clé, valeur)
for cle, valeur in plante.items():
    print(f"  {cle} = {valeur}")

# Ensembles : sans doublon, sans ordre
vues = {"blé", "orge", "blé", "maïs"}
print(len(vues), vues & {"orge", "colza"})

# Tuples : une suite figée
point = (48.58, 7.75)  # latitude, longitude
lat, lon = point  # déballage
print(lat)

# = ne copie pas une liste : même objet
autre = especes
autre.append("lin")
print(especes[-1])
