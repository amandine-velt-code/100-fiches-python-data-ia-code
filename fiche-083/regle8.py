import sys
from importlib.metadata import version

import numpy as np

# Graine fixée : faites tous les tirages avec rng
# (rng.choice) ; en pandas, random_state=2026
rng = np.random.default_rng(2026)

# Versions de Python et des packages, à joindre
with open("versions_python.txt", "w") as f:
    f.write(f"Python {sys.version}\n")
    for paquet in ["numpy", "pandas"]:
        f.write(f"{paquet} {version(paquet)}\n")
