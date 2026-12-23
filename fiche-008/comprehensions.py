hauteurs = [42.5, 38.0, 81.2, 45.1]

# Transformer chaque élément
en_m = [h / 100 for h in hauteurs]
print(en_m)

# Garder ceux qui passent le filtre
hautes = [h for h in hauteurs if h >= 45]
print(hautes)

# zip apparie : ("P01", 42.5), ("P02", 38.0)…
codes = ["P01", "P02", "P03", "P04"]
par_code = {c: h for c, h in zip(codes, hauteurs)}
print(par_code["P03"])

# Compter : get(e, 0) vaut 0 la première fois
releves = ["blé", "orge", "blé", "maïs", "blé"]
compte = {}
for e in releves:
    compte[e] = compte.get(e, 0) + 1
print(compte)
