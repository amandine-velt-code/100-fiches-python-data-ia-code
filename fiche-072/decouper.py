import re

def fixe(t, n=180, r=0):  # r : recouvrement
    debuts = range(0, max(len(t) - r, 1), n - r)
    return [t[i:i + n] for i in debuts]

def phrases(t, n=180):  # phrases entières, ~n
    t = re.sub(r"(?m)^#.*\n", "", t)  # sans titres
    out = [""]
    for p in re.split(r"(?<=\.)\s+|\n+", t):
        if out[-1] and len(out[-1] + p) > n:
            out.append("")  # morceau suivant
        out[-1] = f"{out[-1]} {p}".strip()
    return out

def titres(t):  # une section par titre « ## »
    doc, *secs = re.split(r"\n+## ", t)
    out = [doc[2:] + " > " + s for s in secs]
    return out or [t]  # sans titre : un morceau
