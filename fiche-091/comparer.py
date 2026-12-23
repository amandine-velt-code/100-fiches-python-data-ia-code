"""Compare deux sorties ligne à ligne ; les nombres peuvent différer
de 1 % (taille des couches recompressées si le cache de Docker a été
vidé), le reste doit être identique. Usage : comparer.py a.txt b.txt"""
import re
import sys

NB = re.compile(r"\d+(?:,\d+)?")
a, b = (open(f).read().splitlines() for f in sys.argv[1:3])
assert len(a) == len(b), (len(a), len(b))
for x, y in zip(a, b):
    assert NB.sub("#", x) == NB.sub("#", y), (x, y)
    for u, v in zip(NB.findall(x), NB.findall(y)):
        u, v = (float(w.replace(",", ".")) for w in (u, v))
        assert abs(u - v) <= 0.01 * max(abs(v), 1), (x, y)
