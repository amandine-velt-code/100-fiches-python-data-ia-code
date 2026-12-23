"""Lit « octets|commande » (docker history, du plus récent au plus
ancien) et l'argument 1 (taille de l'archive docker save) ; écrit
le tableau des tailles, en Mo (10^6 octets), virgule décimale."""
import sys

couches = [l.rstrip("\n").split("|", 1) for l in sys.stdin if l.strip()]
base = pip = code = 0
vu_req = False
for taille, cmd in couches:
    t = int(taille)
    if vu_req:
        base += t
    elif "pip install" in cmd:
        pip += t
    else:
        code += t
    if cmd.startswith("COPY requirements.txt"):
        vu_req = True


def mo(o):
    return f"{o / 1e6:7.1f} Mo".replace(".", ",")


print("python:3.15.3-slim (base)    ", mo(base))
print("pip install (pandas, numpy)  ", mo(pip))
print("code, utilisateur, dossiers  ", mo(code))
print("image décompressée (total)   ", mo(base + pip + code))
print("archive docker save          ", mo(int(sys.argv[1])))
