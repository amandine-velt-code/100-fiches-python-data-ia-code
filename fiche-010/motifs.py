import re

notes = ("P01 relevé le 2026-03-14 : 42,5 cm. "
         "P12 relevé le 2026-03-15 : 38 cm.")

# findall : toutes les occurrences du motif
print(re.findall(r"P\d+", notes))

# Groupes ( ) : extraire des morceaux d'une date
m = re.search(r"(\d{4})-(\d{2})-(\d{2})", notes)
if m:  # m : la trouvaille, ou None si rien
    print(m.group(0), m.group(1), m.group(2))

# Avec des ( ), findall ne rend que les groupes
# .*? : n'importe quoi, le moins possible
mesures = re.findall(r"(P\d+).*?([\d,]+) cm", notes)
print(mesures)

# fullmatch : le texte ENTIER suit-il le format ?
for code in ["P07", "P7a", "x12"]:
    trouve = re.fullmatch(r"P\d{2}", code)
    ok = trouve is not None  # None : échec
    print(code, ok)

# sub : remplacer ce qui correspond
texte = "trop    d'espaces   ici"
print(re.sub(r"\s+", " ", texte))
