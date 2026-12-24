import re


def fixe(texte, n=180, recouv=0):  # n caractères
    pas = n - recouv  # recouv : recouvrement
    fin = max(len(texte) - recouv, 1)
    debuts = range(0, fin, pas)
    return [texte[i:i + n] for i in debuts]


def phrases(texte, n=180):  # entières, au plus n
    texte = re.sub(r"(?m)^#.*\n", "", texte)
    bouts = [""]  # les morceaux
    for phr in re.split(r"(?<=\.)\s+|\n+", texte):
        if bouts[-1] and len(bouts[-1] + phr) > n:
            bouts.append("")  # morceau suivant
        bouts[-1] = f"{bouts[-1]} {phr}".strip()
    return bouts


def titres(texte):  # une section par titre « ## »
    doc, *sections = re.split(r"\n+## ", texte)
    titre = doc[2:]  # titre du document, sans #
    bouts = [f"{titre} > {s}" for s in sections]
    return bouts or [texte]  # sans titre : un seul
