"""Vérifie les chiffres de la fiche 93 tirés du code Python
(non imprimé). Relance rnaseq.py."""
import contextlib
import io
import runpy

import numpy as np

with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path("rnaseq.py")
k, a, vrai = g["comptes"], g["alpha_gene"], g["vrai"]
assert len(k) == 869 and vrai.sum() == 84
# dispersions par gène négatives ou nulles, mises à ~0
assert (a <= 0).sum() == 110
# mêmes facteurs de taille que DESeq2 (voir chiffres.R)
sf = [1.383, 0.6982, 1.446, 1.184, 1.145, 0.7176, 0.6374, 1.28]
assert np.allclose(g["tailles"], sf, atol=1e-3)
print("chiffres Python du texte : conformes")
