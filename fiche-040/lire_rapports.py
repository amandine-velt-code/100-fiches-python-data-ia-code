"""Lit le texte des rapports HTML produits par Quarto (titres h2
et paragraphes, sans le titre h1) : une ligne par élément.
Avec --egal A1 B1 A2 B2... : compare le texte des paires
(Python, R) et compte celles qui sont identiques."""
import html
import re
import sys


def texte(fichier):
    s = open(fichier, encoding="utf-8").read()
    s = re.sub(r"<(script|style)\b.*?</\1>", "", s, flags=re.S)
    morceaux = re.findall(r"<(h2|p)\b[^>]*>(.*?)</\1>", s, flags=re.S)
    propre = []
    for _, m in morceaux:
        t = html.unescape(re.sub(r"<[^>]+>", "", m))
        t = re.sub(r"\s+", " ", t).strip()
        if t:
            propre.append(t)
    return propre


if sys.argv[1:2] == ["--egal"]:
    paires = list(zip(sys.argv[2::2], sys.argv[3::2]))
    k = 0
    for a, b in paires:
        if texte(a) == texte(b):
            k += 1
        else:
            print(b, "différent de", a)
    print(f"rapport_r*.html : {k} sur {len(paires)}"
          " identiques à Python.")
    sys.exit(0 if k == len(paires) else 1)

for f in sys.argv[1:]:
    lignes = texte(f)
    print(f, ":", lignes[0] if lignes else "")
    for t in lignes[1:]:
        print("  " + t)
