def en_cm(valeur, unite):
    if unite == "mm":
        return valeur / 10
    return valeur


releves = [(42.5, "cm"), (450, "mm"), (0.39, "m")]
hauteurs = [en_cm(v, u) for v, u in releves]
moyenne = sum(hauteurs) / len(hauteurs)
print(f"Moyenne : {moyenne:.1f} cm")
