# Brouillon de déclaration, tiré du journal
import csv
import textwrap

with open("journal.csv", encoding="utf-8") as f:
    j = list(csv.DictReader(f))
# Arrêt clair si le journal est vide ou sans date
if not j or not all(e["date"] for e in j):
    raise SystemExit("journal vide ou "
                     "date manquante")
def jma(d):  # AAAA-MM-JJ -> JJ/MM/AAAA
    return f"{d[8:]}/{d[5:7]}/{d[:4]}"
def periode(dates):
    # Période d'usage : un jour, ou du … au …
    a, b = jma(min(dates)), jma(max(dates))
    return f"le {a}" if a == b else f"du {a} au {b}"
def uniques(valeurs):
    # Sans doublon, dans l'ordre du journal
    return list(dict.fromkeys(valeurs))
def phrase(o):
    # Une phrase par outil : période, puis usages
    d = [e for e in j if e["outil"] == o]
    usages = ", ".join(
        uniques(e["objectif"] for e in d))
    dates = [e["date"] for e in d]
    p = periode(dates)
    return f"{o}, {p}, pour : {usages}"

outils = uniques(e["outil"] for e in j)
verifs = uniques(e["verification"] for e in j)
texte = (
    "Nous avons utilisé "
    + " ; ".join(phrase(o) for o in outils)
    + ". Vérifications : " + ", ".join(verifs)
    + ". Les auteurs ont relu et validé le code et"
    " le texte, et en assument la responsabilité.")
# 52 caractères au plus, sans couper les mots
lignes = textwrap.wrap(texte, 52,
                       break_long_words=False,
                       break_on_hyphens=False)
with open("declaration.txt", "w",
          encoding="utf-8") as f:
    f.write("\n".join(lignes) + "\n")
