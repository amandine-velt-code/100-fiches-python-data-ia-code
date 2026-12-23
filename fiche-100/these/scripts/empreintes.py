"""Empreinte SHA-256 d'un résultat (fiche 92)."""
import hashlib

import numpy as np
from PIL import Image


def empreinte(f):
    """Un PNG : ses pixels, pas ses octets, que
    métadonnées et compression peuvent changer."""
    if f.suffix == ".png":
        im = Image.open(f).convert("RGBA")
        px = np.asarray(im)
        octets = (str(px.shape).encode()
                  + px.tobytes())
    else:
        octets = f.read_bytes()
    return hashlib.sha256(octets).hexdigest()
