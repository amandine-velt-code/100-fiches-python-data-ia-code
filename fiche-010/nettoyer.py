# Étiquettes saisies à la main, peu homogènes
brut = ["  P01 ; Blé ; 42,5 ",
        "p02;orge;38",
        "P03 ; Maïs;81,2"]

for ligne in brut:
    morceaux = ligne.split(";")  # coupe aux ;
    # strip() de chaque morceau -> 3 variables
    code, esp, h = [x.strip() for x in morceaux]
    code = code.upper()          # p02 -> P02
    esp = esp.lower()            # Blé -> blé
    h = float(h.replace(",", "."))  # en nombre
    print(f"{code} | {esp:<5} | {h:6.1f} cm")

# Recoller des morceaux avec un séparateur
especes = ["blé", "orge", "maïs"]
print(", ".join(especes))

# Tests et découpes simples
nom = "P01_temoin.csv"
print(nom.startswith("P01"), nom.endswith(".csv"))
print("temoin" in nom, nom[:3], nom[-4:])

# Déboguer : = affiche le nom et la valeur
total = 42.5 + 38
print(f"{total=}")
